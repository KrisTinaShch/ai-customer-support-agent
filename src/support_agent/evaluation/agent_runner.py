from time import perf_counter

from support_agent.agent.router import AgentRouter
from support_agent.agent.schemas import AgentAction
from support_agent.evaluation.agent_metrics import (
    build_agent_evaluation_report,
)
from support_agent.evaluation.schemas import (
    AgentEvaluationCase,
    AgentEvaluationCaseResult,
    AgentEvaluationDataset,
    AgentEvaluationReport,
)
from support_agent.services.product_catalog import ProductCatalogService

ORDER_ACTIONS = {
    AgentAction.GET_ORDER,
    AgentAction.REQUEST_CANCELLATION,
}


async def evaluate_agent_case(
    evaluation_case: AgentEvaluationCase,
    *,
    router: AgentRouter,
    product_catalog: ProductCatalogService,
    product_limit: int = 5,
) -> AgentEvaluationCaseResult:
    started_at = perf_counter()

    decision = await router.decide(
        message=evaluation_case.message,
    )

    routing_latency_seconds = perf_counter() - started_at

    order_number_correct = None

    if evaluation_case.expected_action in ORDER_ACTIONS:
        order_number_correct = (
            decision.order_number == evaluation_case.expected_order_number
        )

    retrieved_product_slugs: list[str] = []

    if (
        evaluation_case.expected_product_slug is not None
        and decision.product_query is not None
    ):
        products = await product_catalog.search(
            decision.product_query,
            language=evaluation_case.language,
            limit=product_limit,
        )

        retrieved_product_slugs = [product.slug for product in products]

    product_hit = None

    if evaluation_case.expected_product_slug is not None:
        product_hit = evaluation_case.expected_product_slug in retrieved_product_slugs

    return AgentEvaluationCaseResult(
        case_id=evaluation_case.case_id,
        language=evaluation_case.language,
        expected_action=evaluation_case.expected_action,
        actual_action=decision.action,
        action_correct=(decision.action == evaluation_case.expected_action),
        expected_order_number=(evaluation_case.expected_order_number),
        actual_order_number=decision.order_number,
        order_number_correct=order_number_correct,
        expected_product_slug=(evaluation_case.expected_product_slug),
        actual_product_query=decision.product_query,
        retrieved_product_slugs=retrieved_product_slugs,
        product_hit=product_hit,
        routing_reason=decision.routing_reason,
        latency_seconds=routing_latency_seconds,
    )


async def run_agent_evaluation(
    dataset: AgentEvaluationDataset,
    *,
    router: AgentRouter,
    product_catalog: ProductCatalogService,
    product_limit: int = 5,
) -> AgentEvaluationReport:
    case_results: list[AgentEvaluationCaseResult] = []

    for evaluation_case in dataset.cases:
        case_result = await evaluate_agent_case(
            evaluation_case,
            router=router,
            product_catalog=product_catalog,
            product_limit=product_limit,
        )

        case_results.append(case_result)

    return build_agent_evaluation_report(case_results)
