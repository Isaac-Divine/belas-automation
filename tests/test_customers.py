from fastapi.testclient import TestClient

BASE = "/api/v1/customers"


def test_create_customer(client: TestClient, customer_payload: dict) -> None:
    response = client.post(BASE, json=customer_payload)

    assert response.status_code == 201
    body = response.json()
    assert body["id"] > 0
    assert body["full_name"] == "Ada Okafor"
    assert body["email"] == "ada@example.com"
    assert body["created_at"]
    assert body["updated_at"]


def test_get_customer(client: TestClient, customer: dict) -> None:
    response = client.get(f"{BASE}/{customer['id']}")

    assert response.status_code == 200
    assert response.json()["email"] == "ada@example.com"


def test_list_customers(client: TestClient, customer: dict) -> None:
    response = client.get(BASE)

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [customer["id"]]


def test_update_customer(client: TestClient, customer: dict) -> None:
    new_data = {
        "full_name": "Ada Okafor-Bello",
        "email": "ada.bello@example.com",
        "phone": None,
        "company": "Bello Freight",
        "notes": None,
    }

    response = client.put(f"{BASE}/{customer['id']}", json=new_data)

    assert response.status_code == 200
    body = response.json()
    assert body["full_name"] == "Ada Okafor-Bello"
    assert body["company"] == "Bello Freight"
    assert body["phone"] is None
    assert client.get(f"{BASE}/{customer['id']}").json()["email"] == "ada.bello@example.com"


def test_delete_customer(client: TestClient, customer: dict) -> None:
    response = client.delete(f"{BASE}/{customer['id']}")

    assert response.status_code == 204
    assert client.get(f"{BASE}/{customer['id']}").status_code == 404


def test_delete_customer_also_deletes_their_leads_and_appointments(
    client: TestClient, customer: dict
) -> None:
    lead = client.post(
        "/api/v1/leads",
        json={"customer_id": customer["id"], "source": "website", "service_requested": "Setup"},
    ).json()
    appointment = client.post(
        "/api/v1/appointments",
        json={
            "customer_id": customer["id"],
            "title": "Kickoff call",
            "scheduled_at": "2030-01-15T10:00:00Z",
        },
    ).json()

    client.delete(f"{BASE}/{customer['id']}")

    assert client.get(f"/api/v1/leads/{lead['id']}").status_code == 404
    assert client.get(f"/api/v1/appointments/{appointment['id']}").status_code == 404


def test_create_customer_rejects_invalid_email(client: TestClient, customer_payload: dict) -> None:
    customer_payload["email"] = "not-an-email"

    response = client.post(BASE, json=customer_payload)

    assert response.status_code == 422


def test_create_customer_rejects_invalid_phone(client: TestClient, customer_payload: dict) -> None:
    customer_payload["phone"] = "call me maybe"

    response = client.post(BASE, json=customer_payload)

    assert response.status_code == 422


def test_create_customer_requires_full_name(client: TestClient, customer_payload: dict) -> None:
    del customer_payload["full_name"]

    response = client.post(BASE, json=customer_payload)

    assert response.status_code == 422


def test_get_missing_customer_returns_404(client: TestClient) -> None:
    response = client.get(f"{BASE}/9999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Customer with id 9999 not found"}


def test_update_missing_customer_returns_404(client: TestClient, customer_payload: dict) -> None:
    response = client.put(f"{BASE}/9999", json=customer_payload)

    assert response.status_code == 404


def test_delete_missing_customer_returns_404(client: TestClient) -> None:
    response = client.delete(f"{BASE}/9999")

    assert response.status_code == 404


def test_id_larger_than_database_integer_returns_422(client: TestClient) -> None:
    response = client.get(f"{BASE}/99999999999")

    assert response.status_code == 422
