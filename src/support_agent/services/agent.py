from dataclasses import dataclass
from uuid import uuid4

from langgraph.graph.state import CompiledStateGraph
from langgraph.types import Command

from support_agent.agent.schemas import AgentAction
from support_agent.agent.state import AgentState
from support_agent.llm.citations import CitedSource
from support_agent.rag.schemas import DocumentLanguage
from support_agent.schemas.order import OrderResponse
from support_agent.schemas.product import ProductResponse


class NoPendingCancellationError(RuntimeError):
    pass


@dataclass(frozen=True)
class AgentResult:
    conversation_id: str
    action: AgentAction
    answer: str
    sources: tuple[CitedSource, ...]
    order: OrderResponse | None
    requires_confirmation: bool
    products: tuple[ProductResponse, ...] = ()


class AgentService:
    def __init__(
        self,
        graph: CompiledStateGraph,
    ) -> None:
        self.graph = graph

    async def send_message(
        self,
        *,
        message: str,
        language: DocumentLanguage,
        conversation_id: str | None = None,
    ) -> AgentResult:
        current_conversation_id = conversation_id or str(uuid4())

        state = await self.graph.ainvoke(
            AgentState(
                message=message,
                language=language,
            ),
            config=self._build_config(current_conversation_id),
        )

        return self._build_result(
            state,
            conversation_id=current_conversation_id,
        )

    @staticmethod
    def _build_config(
        conversation_id: str,
    ) -> dict[str, dict[str, str]]:
        return {
            "configurable": {
                "thread_id": conversation_id,
            },
        }

    @staticmethod
    def _build_result(
        state: AgentState,
        *,
        conversation_id: str,
    ) -> AgentResult:
        decision = state["decision"]

        return AgentResult(
            conversation_id=conversation_id,
            action=decision.action,
            answer=state["answer"],
            sources=state.get("sources", ()),
            order=state.get("order"),
            products=state.get("products", ()),
            requires_confirmation=state.get(
                "requires_confirmation",
                False,
            ),
        )

    async def confirm_cancellation(
        self,
        *,
        conversation_id: str,
        approved: bool,
    ) -> AgentResult:
        config = self._build_config(conversation_id)
        snapshot = await self.graph.aget_state(config)

        has_pending_cancellation = any(
            isinstance(interrupt.value, dict)
            and interrupt.value.get("action") == "cancel_order"
            for task in snapshot.tasks
            for interrupt in task.interrupts
        )

        if not has_pending_cancellation:
            raise NoPendingCancellationError(
                "The conversation is not waiting for cancellation confirmation."
            )

        state = await self.graph.ainvoke(
            Command(
                resume={
                    "approved": approved,
                }
            ),
            config=config,
        )

        return self._build_result(
            state,
            conversation_id=conversation_id,
        )
