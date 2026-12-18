import pytest

from support_agent.agent.schemas import AgentAction
from support_agent.evaluation.agent_metrics import build_agent_evaluation_report
from support_agent.evaluation.schemas import AgentEvaluationCaseResult
from support_agent.rag.schemas import DocumentLanguage


def make_case_result(
    case_id: str,
    *,
    action_correct: bool,
    latency_seconds: float,
    order_number_correct: bool | None = None,
    product_hit: bool | None = None,
) -> AgentEvaluationCaseResult:
    expected_action = AgentAction.SEARCH_KNOWLEDGE
    actual_action = expected_action if action_correct else AgentAction.UNSUPPORTED

    expected_order_number = "DEMO-1001" if order_number_correct is not None else None
    actual_order_number = (
        expected_order_number
        if order_number_correct is True
        else "DEMO-9999"
        if order_number_correct is False
        else None
    )

    expected_product_slug = "carbon-travel-tripod" if product_hit is not None else None
    retrieved_product_slugs = (
        [expected_product_slug]
        if product_hit is True and expected_product_slug is not None
        else ["another-product"]
        if product_hit is False
        else []
    )

    return AgentEvaluationCaseResult(
        case_id=case_id,
        language=DocumentLanguage.ENGLISH,
        expected_action=expected_action,
        actual_action=actual_action,
        action_correct=action_correct,
        expected_order_number=expected_order_number,
        actual_order_number=actual_order_number,
        order_number_correct=order_number_correct,
        expected_product_slug=expected_product_slug,
        actual_product_query=("carbon tripod" if product_hit is not None else None),
        retrieved_product_slugs=retrieved_product_slugs,
        product_hit=product_hit,
        routing_reason="Test routing reason.",
        latency_seconds=latency_seconds,
    )


def test_build_agent_evaluation_report_calculates_metrics() -> None:
    results = [
        make_case_result("knowledge", action_correct=True, latency_seconds=1.0),
        make_case_result(
            "order-correct",
            action_correct=True,
            order_number_correct=True,
            latency_seconds=2.0,
        ),
        make_case_result(
            "order-wrong",
            action_correct=False,
            order_number_correct=False,
            latency_seconds=3.0,
        ),
        make_case_result(
            "product",
            action_correct=True,
            product_hit=True,
            latency_seconds=4.0,
        ),
        make_case_result("unsupported", action_correct=True, latency_seconds=5.0),
    ]

    report = build_agent_evaluation_report(results)

    assert report.action_accuracy == pytest.approx(0.8)
    assert report.order_number_case_count == 2
    assert report.order_number_accuracy == pytest.approx(0.5)
    assert report.product_case_count == 1
    assert report.product_hit_rate == pytest.approx(1.0)
    assert report.mean_routing_latency_seconds == pytest.approx(3.0)
    assert report.case_results == results


def test_build_agent_evaluation_report_uses_none_for_missing_optional_cases() -> None:
    result = make_case_result(
        "knowledge",
        action_correct=True,
        latency_seconds=0.25,
    )

    report = build_agent_evaluation_report([result])

    assert report.order_number_case_count == 0
    assert report.order_number_accuracy is None
    assert report.product_case_count == 0
    assert report.product_hit_rate is None


def test_build_agent_evaluation_report_rejects_empty_results() -> None:
    with pytest.raises(
        ValueError,
        match="Agent evaluation results must not be empty",
    ):
        build_agent_evaluation_report([])
