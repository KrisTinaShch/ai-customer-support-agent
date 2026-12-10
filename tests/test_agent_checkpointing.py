from psycopg.conninfo import conninfo_to_dict

from support_agent.agent.checkpointing import (
    create_checkpoint_connection_info,
)
from support_agent.core.config import Settings


def test_create_checkpoint_connection_info() -> None:
    settings = Settings(
        postgres_db="customer_support",
        postgres_user="support_agent_owner",
        postgres_password="secret password",
        postgres_host="database.example.com",
        postgres_port=5433,
    )

    connection_parameters = conninfo_to_dict(
        create_checkpoint_connection_info(settings),
    )

    assert connection_parameters == {
        "dbname": "customer_support",
        "host": "database.example.com",
        "password": "secret password",
        "port": "5433",
        "user": "support_agent_owner",
    }
