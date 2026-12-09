from support_agent.agent.router import AgentRouter
from support_agent.agent.schemas import AgentDecision
from support_agent.agent.state import AgentState
from support_agent.rag.schemas import DocumentLanguage
from support_agent.schemas.order import OrderStatus
from support_agent.services.order_lookup import OrderLookupService
from support_agent.services.rag_answer import RagAnswerService

BULGARIAN_ORDER_STATUS_LABELS = {
    OrderStatus.PENDING: "очаква обработка",
    OrderStatus.PROCESSING: "обработва се",
    OrderStatus.SHIPPED: "изпратена",
    OrderStatus.DELIVERED: "доставена",
    OrderStatus.CANCELED: "отменена",
}


class AgentNodes:
    def __init__(
        self,
        router: AgentRouter,
        rag_answer_service: RagAnswerService,
        order_lookup_service: OrderLookupService,
    ) -> None:
        self.router = router
        self.rag_answer_service = rag_answer_service
        self.order_lookup_service = order_lookup_service

    async def classify_request(
        self,
        state: AgentState,
    ) -> dict[str, AgentDecision]:
        decision = await self.router.decide(
            message=state["message"],
        )

        return {
            "decision": decision,
        }

    async def search_knowledge(
        self,
        state: AgentState,
    ) -> dict[str, object]:
        result = await self.rag_answer_service.answer(
            question=state["message"],
            language=state["language"],
        )

        return {
            "answer": result.answer,
            "sources": result.sources,
            "requires_confirmation": False,
        }

    async def get_order(
        self,
        state: AgentState,
    ) -> dict[str, object]:
        decision = state["decision"]
        language = state["language"]
        order_number = decision.order_number

        if order_number is None:
            answer = (
                "Моля, посочете номера на поръчката."
                if language is DocumentLanguage.BULGARIAN
                else "Please provide the order number."
            )

            return {
                "answer": answer,
                "sources": (),
                "requires_confirmation": False,
            }

        order = await self.order_lookup_service.get_order(
            order_number,
        )

        if order is None:
            answer = (
                f"Не беше намерена поръчка с номер {order_number}."
                if language is DocumentLanguage.BULGARIAN
                else f"Order {order_number} was not found."
            )

            return {
                "answer": answer,
                "sources": (),
                "requires_confirmation": False,
            }

        if language is DocumentLanguage.BULGARIAN:
            status_label = BULGARIAN_ORDER_STATUS_LABELS[order.status]
            cancellation_text = (
                "Поръчката може да бъде отменена."
                if order.can_be_canceled
                else "Поръчката не може да бъде отменена при текущия статус."
            )
            answer = (
                f"Поръчка {order.order_number} е със статус "
                f"„{status_label}“. {cancellation_text}"
            )
        else:
            cancellation_text = (
                "The order can be canceled."
                if order.can_be_canceled
                else "The order cannot be canceled in its current status."
            )
            answer = (
                f"Order {order.order_number} has status "
                f'"{order.status.value}". {cancellation_text}'
            )

        return {
            "answer": answer,
            "sources": (),
            "order": order,
            "requires_confirmation": False,
        }
