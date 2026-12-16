from langgraph.types import interrupt

from support_agent.agent.router import AgentRouter
from support_agent.agent.schemas import (
    AgentDecision,
    CancellationApproval,
)
from support_agent.agent.state import AgentState
from support_agent.rag.schemas import DocumentLanguage
from support_agent.schemas.order import OrderStatus
from support_agent.services.order_cancellation import (
    OrderCancellationService,
)
from support_agent.services.order_lookup import OrderLookupService
from support_agent.services.product_answer import ProductAnswerService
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
        order_cancellation_service: OrderCancellationService,
        product_answer_service: ProductAnswerService,
    ) -> None:
        self.router = router
        self.rag_answer_service = rag_answer_service
        self.order_lookup_service = order_lookup_service
        self.order_cancellation_service = order_cancellation_service
        self.product_answer_service = product_answer_service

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

    async def search_products(
        self,
        state: AgentState,
    ) -> dict[str, object]:
        decision = state["decision"]
        language = state["language"]
        product_query = decision.product_query

        if product_query is None:
            answer = (
                "Моля, посочете името или артикулния номер на продукта."
                if language == DocumentLanguage.BULGARIAN
                else "Please provide the product name or SKU."
            )

            return {
                "answer": answer,
                "sources": (),
                "requires_confirmation": False,
            }

        result = await self.product_answer_service.answer(
            question=state["message"],
            product_query=product_query,
            language=language,
        )

        return {
            "answer": result.answer,
            "sources": (),
            "products": result.products,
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
                if language == DocumentLanguage.BULGARIAN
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
                if language == DocumentLanguage.BULGARIAN
                else f"Order {order_number} was not found."
            )

            return {
                "answer": answer,
                "sources": (),
                "requires_confirmation": False,
            }

        if language == DocumentLanguage.BULGARIAN:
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

    async def request_cancellation(
        self,
        state: AgentState,
    ) -> dict[str, object]:
        decision = state["decision"]
        language = state["language"]
        order_number = decision.order_number

        if order_number is None:
            answer = (
                "Моля, посочете номера на поръчката, която искате да отмените."
                if language == DocumentLanguage.BULGARIAN
                else "Please provide the number of the order you want to cancel."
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
                if language == DocumentLanguage.BULGARIAN
                else f"Order {order_number} was not found."
            )

            return {
                "answer": answer,
                "sources": (),
                "requires_confirmation": False,
            }

        if not order.can_be_canceled:
            if language == DocumentLanguage.BULGARIAN:
                status_label = BULGARIAN_ORDER_STATUS_LABELS[order.status]
                answer = (
                    f"Поръчка {order.order_number} е със статус "
                    f"„{status_label}“ и не може да бъде отменена."
                )
            else:
                answer = (
                    f"Order {order.order_number} has status "
                    f'"{order.status.value}" and cannot be canceled.'
                )

            return {
                "answer": answer,
                "sources": (),
                "order": order,
                "requires_confirmation": False,
            }

        answer = (
            (
                f"Поръчка {order.order_number} може да бъде отменена. "
                "Потвърждавате ли отмяната?"
            )
            if language == DocumentLanguage.BULGARIAN
            else (
                f"Order {order.order_number} can be canceled. "
                "Do you confirm the cancellation?"
            )
        )

        return {
            "answer": answer,
            "sources": (),
            "order": order,
            "requires_confirmation": True,
        }

    async def confirm_cancellation(
        self,
        state: AgentState,
    ) -> dict[str, object]:
        order = state["order"]
        language = state["language"]

        question = (
            f"Потвърждавате ли отмяната на поръчка {order.order_number}?"
            if language == DocumentLanguage.BULGARIAN
            else f"Do you confirm cancellation of order {order.order_number}?"
        )

        approval = interrupt(
            {
                "action": "cancel_order",
                "order_number": order.order_number,
                "question": question,
            },
            response_schema=CancellationApproval,
        )

        if not approval.approved:
            answer = (
                f"Поръчка {order.order_number} не беше отменена."
                if language == DocumentLanguage.BULGARIAN
                else f"Order {order.order_number} was not canceled."
            )

            return {
                "answer": answer,
                "sources": (),
                "requires_confirmation": False,
            }

        canceled_order = await self.order_cancellation_service.cancel(
            order.order_number,
            confirmed=True,
        )

        answer = (
            f"Поръчка {order.order_number} беше отменена успешно."
            if language == DocumentLanguage.BULGARIAN
            else f"Order {order.order_number} was canceled successfully."
        )

        return {
            "answer": answer,
            "sources": (),
            "order": canceled_order,
            "requires_confirmation": False,
        }

    async def unsupported(
        self,
        state: AgentState,
    ) -> dict[str, object]:
        language = state["language"]

        answer = (
            (
                "Мога да помогна с правилата на магазина, "
                "статуса на поръчка и отмяна на поръчка."
            )
            if language == DocumentLanguage.BULGARIAN
            else (
                "I can help with store policies, order status, and order cancellation."
            )
        )

        return {
            "answer": answer,
            "sources": (),
            "requires_confirmation": False,
        }
