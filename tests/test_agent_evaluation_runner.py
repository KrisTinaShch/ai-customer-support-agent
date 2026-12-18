import asyncio
from unittest.mock import AsyncMock, Mock, call

import pytest

from support_agent.agent.router import AgentRouter
from support_agent.agent.schemas import AgentAction, AgentDecision
from support_agent.evaluation.agent_runner import (
    evaluate_agent_case,
    run_agent_evaluation,
)
from support_agent.evaluation.schemas import (
    AgentEvaluationCase,
    AgentEvaluationDataset,
)
from support_agent.rag.schemas import DocumentLanguage
from support_agent.services.product_catalog import ProductCatalogService


def build_router(*decisions: AgentDecision) -> Mock:
    router = Mock(spec=AgentRouter)
    router.decide = AsyncMock(side_effect=decisions)
    return router


def build_product_catalog(*, product_slugs: list[str] | None = None) -> Mock:
    product_catalog = Mock(spec=ProductCatalogService)
    products = [Mock(slug=slug) for slug in product_slugs or []]
    product_catalog.search = AsyncMock(return_value=products)
    return product_catalog


def test_evaluate_agent_case_checks_order_number() -> None:
    decision = AgentDecision(
        action=AgentAction.GET_ORDER,
        order_number="DEMO-1003",
        routing_reason="The customer asks for an order status.",
    )
    router = build_router(decision)
    product_catalog = build_product_catalog()
    evaluation_case = AgentEvaluationCase(
        case_id="order-status",
        language=DocumentLanguage.ENGLISH,
        message="Where is order DEMO-1003?",
        expected_action=AgentAction.GET_ORDER,
        expected_order_number="DEMO-1003",
    )

    result = asyncio.run(
        evaluate_agent_case(
            evaluation_case,
            router=router,
            product_catalog=product_catalog,
        )
    )

    assert result.action_correct is True
    assert result.order_number_correct is True
    assert result.actual_order_number == "DEMO-1003"
    assert result.product_hit is None
    assert result.latency_seconds >= 0.0
    product_catalog.search.assert_not_awaited()


def test_evaluate_agent_case_searches_for_expected_product() -> None:
    decision = AgentDecision(
        action=AgentAction.SEARCH_PRODUCTS,
        product_query="Карбонов статив C42",
        routing_reason="The customer asks about a product.",
    )
    router = build_router(decision)
    product_catalog = build_product_catalog(
        product_slugs=["carbon-travel-tripod", "another-tripod"]
    )
    evaluation_case = AgentEvaluationCase(
        case_id="product-search",
        language=DocumentLanguage.BULGARIAN,
        message="Има ли Карбонов статив C42?",
        expected_action=AgentAction.SEARCH_PRODUCTS,
        expected_product_slug="carbon-travel-tripod",
    )

    result = asyncio.run(
        evaluate_agent_case(
            evaluation_case,
            router=router,
            product_catalog=product_catalog,
            product_limit=3,
        )
    )

    assert result.action_correct is True
    assert result.product_hit is True
    assert result.retrieved_product_slugs == [
        "carbon-travel-tripod",
        "another-tripod",
    ]
    product_catalog.search.assert_awaited_once_with(
        "Карбонов статив C42",
        language=DocumentLanguage.BULGARIAN,
        limit=3,
    )


def test_run_agent_evaluation_builds_report_for_all_cases() -> None:
    router = build_router(
        AgentDecision(
            action=AgentAction.SEARCH_KNOWLEDGE,
            routing_reason="The customer asks about store policy.",
        ),
        AgentDecision(
            action=AgentAction.UNSUPPORTED,
            order_number="DEMO-1003",
            routing_reason="Incorrect routing decision.",
        ),
    )
    product_catalog = build_product_catalog()
    dataset = AgentEvaluationDataset(
        version="1.0",
        cases=[
            AgentEvaluationCase(
                case_id="policy",
                language=DocumentLanguage.ENGLISH,
                message="What is the return period?",
                expected_action=AgentAction.SEARCH_KNOWLEDGE,
            ),
            AgentEvaluationCase(
                case_id="order",
                language=DocumentLanguage.ENGLISH,
                message="Where is order DEMO-1003?",
                expected_action=AgentAction.GET_ORDER,
                expected_order_number="DEMO-1003",
            ),
        ],
    )

    report = asyncio.run(
        run_agent_evaluation(
            dataset,
            router=router,
            product_catalog=product_catalog,
        )
    )

    assert report.action_accuracy == pytest.approx(0.5)
    assert report.order_number_case_count == 1
    assert report.order_number_accuracy == pytest.approx(1.0)
    assert len(report.case_results) == 2
    assert router.decide.await_args_list == [
        call(message="What is the return period?"),
        call(message="Where is order DEMO-1003?"),
    ]
