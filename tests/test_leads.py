from fastapi.testclient import TestClient

BASE = "/api/v1/leads"


def lead_payload(customer_id: int) -> dict:
    return {
        "customer_id": customer_id,
        "source": "website",
        "service_requested": "Workflow automation",
        "message": "We want to automate invoicing.",
    }


def test_create_lead_uses_default_status_and_priority(client: TestClient, customer: dict) -> None:
    response = client.post(BASE, json=lead_payload(customer["id"]))

    assert response.status_code == 201
    body = response.json()
    assert body["customer_id"] == customer["id"]
    assert body["status"] == "new"
    assert body["priority"] == "medium"


def test_create_lead_with_explicit_priority(client: TestClient, customer: dict) -> None:
    payload = lead_payload(customer["id"]) | {"priority": "high"}

    response = client.post(BASE, json=payload)

    assert response.status_code == 201
    assert response.json()["priority"] == "high"


def test_get_and_list_leads(client: TestClient, customer: dict) -> None:
    lead = client.post(BASE, json=lead_payload(customer["id"])).json()

    assert client.get(f"{BASE}/{lead['id']}").json()["id"] == lead["id"]
    assert [item["id"] for item in client.get(BASE).json()] == [lead["id"]]


def test_change_lead_status(client: TestClient, customer: dict) -> None:
    lead = client.post(BASE, json=lead_payload(customer["id"])).json()

    response = client.patch(f"{BASE}/{lead['id']}/status", json={"status": "qualified"})

    assert response.status_code == 200
    assert response.json()["status"] == "qualified"
    assert client.get(f"{BASE}/{lead['id']}").json()["status"] == "qualified"


def test_change_lead_status_rejects_invalid_status(client: TestClient, customer: dict) -> None:
    lead = client.post(BASE, json=lead_payload(customer["id"])).json()

    response = client.patch(f"{BASE}/{lead['id']}/status", json={"status": "archived"})

    assert response.status_code == 422


def test_create_lead_rejects_invalid_priority(client: TestClient, customer: dict) -> None:
    payload = lead_payload(customer["id"]) | {"priority": "urgent"}

    response = client.post(BASE, json=payload)

    assert response.status_code == 422


def test_create_lead_requires_source(client: TestClient, customer: dict) -> None:
    payload = lead_payload(customer["id"])
    del payload["source"]

    response = client.post(BASE, json=payload)

    assert response.status_code == 422


def test_create_lead_for_missing_customer_returns_404(client: TestClient) -> None:
    response = client.post(BASE, json=lead_payload(9999))

    assert response.status_code == 404
    assert response.json() == {"detail": "Customer with id 9999 not found"}


def test_get_missing_lead_returns_404(client: TestClient) -> None:
    response = client.get(f"{BASE}/9999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Lead with id 9999 not found"}


def test_change_status_of_missing_lead_returns_404(client: TestClient) -> None:
    response = client.patch(f"{BASE}/9999/status", json={"status": "contacted"})

    assert response.status_code == 404
