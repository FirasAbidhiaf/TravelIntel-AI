import pytest

from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError

import src.api as api_module


ENDPOINT = "/imports/multi-supplier"
TEST_API_KEY = "test-api-key"


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("IMPORT_API_KEY", TEST_API_KEY)

    with TestClient(api_module.app) as test_client:
        yield test_client


def test_successful_multi_supplier_import(client, monkeypatch):

    expected_result = {
        "status": "success",
        "total_suppliers": 2,
        "failed_suppliers": 0,
        "total_collected": 12,
        "valid_offers": 7,
        "rejected_offers": 5,
        "database_offers_processed": 7,
        "supplier_failures": [],
        "quarantine_path": "test_quarantine.json"
    }

    monkeypatch.setattr(
        api_module,
        "run_multi_supplier_pipeline",
        lambda: expected_result
    )

    response = client.post(
        ENDPOINT,
        headers={"x-api-key": TEST_API_KEY}
    )

    assert response.status_code == 200
    assert response.json() == expected_result


def test_partial_supplier_failure(client, monkeypatch):

    expected_result = {
        "status": "partial_success",
        "total_suppliers": 2,
        "failed_suppliers": 1,
        "total_collected": 9,
        "valid_offers": 4,
        "rejected_offers": 5,
        "database_offers_processed": 4,
        "supplier_failures": [
            {
                "supplier": "supplier_b",
                "error_type": "FileNotFoundError",
                "error": "Supplier file not found"
            }
        ],
        "quarantine_path": "test_quarantine.json"
    }

    monkeypatch.setattr(
        api_module,
        "run_multi_supplier_pipeline",
        lambda: expected_result
    )

    response = client.post(
        ENDPOINT,
        headers={"x-api-key": TEST_API_KEY}
    )

    assert response.status_code == 200
    assert response.json() == expected_result


def test_all_suppliers_failed(client, monkeypatch):

    def failing_pipeline():
        raise RuntimeError("All supplier collections failed")

    monkeypatch.setattr(
        api_module,
        "run_multi_supplier_pipeline",
        failing_pipeline
    )

    response = client.post(
        ENDPOINT,
        headers={"x-api-key": TEST_API_KEY}
    )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "Multi-supplier pipeline failed."
    )


@pytest.mark.parametrize(
    "headers",
    [
        {},
        {"x-api-key": "wrong-key"}
    ]
)
def test_unauthorized_import(client, monkeypatch, headers):

    def forbidden_pipeline():
        pytest.fail("Unauthorized request triggered the pipeline")

    monkeypatch.setattr(
        api_module,
        "run_multi_supplier_pipeline",
        forbidden_pipeline
    )

    response = client.post(
        ENDPOINT,
        headers=headers
    )

    assert response.status_code == 401


def test_database_failure(client, monkeypatch):

    def failing_pipeline():
        raise SQLAlchemyError("Database unavailable")

    monkeypatch.setattr(
        api_module,
        "run_multi_supplier_pipeline",
        failing_pipeline
    )

    response = client.post(
        ENDPOINT,
        headers={"x-api-key": TEST_API_KEY}
    )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "Multi-supplier pipeline failed."
    )


def test_api_key_not_configured(client, monkeypatch):

    monkeypatch.delenv("IMPORT_API_KEY", raising=False)

    def forbidden_pipeline():
        pytest.fail("Pipeline executed without configured API key")

    monkeypatch.setattr(
        api_module,
        "run_multi_supplier_pipeline",
        forbidden_pipeline
    )

    response = client.post(
        ENDPOINT,
        headers={"x-api-key": TEST_API_KEY}
    )

    assert response.status_code == 503