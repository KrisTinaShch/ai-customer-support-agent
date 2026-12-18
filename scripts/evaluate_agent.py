import asyncio
from pathlib import Path

from support_agent.agent.router import AgentRouter
from support_agent.core.config import Settings
from support_agent.db.session import async_session_factory
from support_agent.evaluation.agent_runner import run_agent_evaluation
from support_agent.evaluation.loaders import (
    load_agent_evaluation_dataset,
)
from support_agent.llm.client import OllamaChatClient
from support_agent.services.product_catalog import ProductCatalogService

DATASET_PATH = Path("evaluation/agent_cases.yaml")


async def run_evaluation() -> None:
    settings = Settings()

    dataset = load_agent_evaluation_dataset(DATASET_PATH)

    chat_client = OllamaChatClient(
        base_url=settings.ollama_base_url,
        model=settings.ollama_model,
        timeout_seconds=settings.ollama_timeout_seconds,
        temperature=settings.ollama_temperature,
        seed=settings.ollama_seed,
    )

    router = AgentRouter(generator=chat_client)

    product_catalog = ProductCatalogService(
        session_factory=async_session_factory,
    )

    try:
        report = await run_agent_evaluation(
            dataset,
            router=router,
            product_catalog=product_catalog,
        )
    finally:
        await chat_client.close()

    print("\nAgent evaluation")
    print(f"Model: {settings.ollama_model}")
    print(f"Cases: {len(report.case_results)}")
    print(f"Action accuracy: {report.action_accuracy:.4f}")
    print(f"Mean routing latency: {report.mean_routing_latency_seconds:.3f} s")

    if report.order_number_accuracy is not None:
        print(f"Order number accuracy: {report.order_number_accuracy:.4f}")

    if report.product_hit_rate is not None:
        print(f"Product hit rate: {report.product_hit_rate:.4f}")

    print("\nCase results:")

    for result in report.case_results:
        print(f"\n- {result.case_id}")
        print(f"  Expected action: {result.expected_action.value}")
        print(f"  Actual action: {result.actual_action.value}")
        print(f"  Action correct: {result.action_correct}")
        print(f"  Latency: {result.latency_seconds:.3f} s")

        if result.order_number_correct is not None:
            print(f"  Order number correct: {result.order_number_correct}")

        if result.product_hit is not None:
            print(f"  Product hit: {result.product_hit}")
            print(f"  Retrieved products: {result.retrieved_product_slugs}")

        print(f"  Reason: {result.routing_reason}")


def main() -> None:
    asyncio.run(run_evaluation())


if __name__ == "__main__":
    main()
