from collections.abc import Sequence

from support_agent.evaluation.schemas import (
    AgentEvaluationCaseResult,
    AgentEvaluationReport,
)


def build_agent_evaluation_report(
    case_results: Sequence[AgentEvaluationCaseResult],
) -> AgentEvaluationReport:
    if not case_results:
        raise ValueError("Agent evaluation results must not be empty.")

    order_results = [
        result for result in case_results if result.order_number_correct is not None
    ]

    product_results = [
        result for result in case_results if result.product_hit is not None
    ]

    action_accuracy = sum(result.action_correct for result in case_results) / len(
        case_results
    )

    order_number_accuracy = (
        sum(result.order_number_correct is True for result in order_results)
        / len(order_results)
        if order_results
        else None
    )

    product_hit_rate = (
        sum(result.product_hit is True for result in product_results)
        / len(product_results)
        if product_results
        else None
    )

    mean_routing_latency_seconds = sum(
        result.latency_seconds for result in case_results
    ) / len(case_results)

    return AgentEvaluationReport(
        action_accuracy=action_accuracy,
        order_number_case_count=len(order_results),
        order_number_accuracy=order_number_accuracy,
        product_case_count=len(product_results),
        product_hit_rate=product_hit_rate,
        mean_routing_latency_seconds=mean_routing_latency_seconds,
        case_results=list(case_results),
    )
