import pytest
from fastapi.testclient import TestClient

from backend.app.main import create_app


@pytest.fixture(scope="module")
def client():
    return TestClient(create_app())


class TestHealthEndpoint:
    def test_health_returns_200(self, client: TestClient):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}


class TestInvoicesEndpoint:
    def test_returns_200_with_data(self, client: TestClient):
        response = client.get("/v1/invoices")
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "count" in data
        assert data["count"] == len(data["data"])

    def test_returns_expected_count(self, client: TestClient):
        response = client.get("/v1/invoices")
        assert response.json()["count"] == 13

    def test_each_entry_has_required_fields(self, client: TestClient):
        response = client.get("/v1/invoices")
        required_fields = {
            "invoice_id",
            "invoice_number",
            "customer_id",
            "customer_name",
            "customer_email",
            "issue_date",
            "due_date",
            "status",
            "line_item_count",
            "subtotal",
            "tax_amount",
            "total_amount",
            "total_paid",
            "balance_due",
            "payment_count",
            "created_at",
            "updated_at",
        }
        for entry in response.json()["data"]:
            assert required_fields.issubset(entry.keys())

    def test_status_values_are_valid(self, client: TestClient):
        valid_statuses = {"paid", "pending", "overdue", "cancelled"}
        response = client.get("/v1/invoices")
        for entry in response.json()["data"]:
            assert entry["status"] in valid_statuses

    def test_balance_due_calculation_is_consistent(self, client: TestClient):
        response = client.get("/v1/invoices")
        for entry in response.json()["data"]:
            expected = round(entry["total_amount"] - entry["total_paid"], 2)
            assert entry["balance_due"] == expected

    def test_paid_invoices_have_zero_balance(self, client: TestClient):
        response = client.get("/v1/invoices")
        paid = [e for e in response.json()["data"] if e["status"] == "paid"]
        assert len(paid) > 0, "Expected at least one paid invoice in seed data"
        for entry in paid:
            assert entry["balance_due"] == 0.0
            assert entry["total_paid"] == entry["total_amount"]

    def test_ordering_is_by_date_desc(self, client: TestClient):
        response = client.get("/v1/invoices")
        dates = [e["issue_date"] for e in response.json()["data"]]
        assert dates == sorted(dates, reverse=True)

    def test_content_type_is_json(self, client: TestClient):
        response = client.get("/v1/invoices")
        assert "application/json" in response.headers["content-type"]
