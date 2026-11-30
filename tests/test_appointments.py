from fastapi.testclient import TestClient

BASE = "/api/v1/appointments"


def appointment_payload(customer_id: int) -> dict:
    return {
        "customer_id": customer_id,
        "title": "Discovery call",
        "description": "Discuss automation needs",
        "scheduled_at": "2030-01-15T10:00:00Z",
    }


def test_create_appointment(client: TestClient, customer: dict) -> None:
    response = client.post(BASE, json=appointment_payload(customer["id"]))

    assert response.status_code == 201
    body = response.json()
    assert body["customer_id"] == customer["id"]
    assert body["title"] == "Discovery call"
    assert body["status"] == "scheduled"
    assert body["scheduled_at"].startswith("2030-01-15T10:00:00")


def test_get_and_list_appointments(client: TestClient, customer: dict) -> None:
    appointment = client.post(BASE, json=appointment_payload(customer["id"])).json()

    assert client.get(f"{BASE}/{appointment['id']}").json()["id"] == appointment["id"]
    assert [item["id"] for item in client.get(BASE).json()] == [appointment["id"]]


def test_change_appointment_status(client: TestClient, customer: dict) -> None:
    appointment = client.post(BASE, json=appointment_payload(customer["id"])).json()

    response = client.patch(f"{BASE}/{appointment['id']}/status", json={"status": "completed"})

    assert response.status_code == 200
    assert response.json()["status"] == "completed"
    assert client.get(f"{BASE}/{appointment['id']}").json()["status"] == "completed"


def test_change_appointment_status_rejects_invalid_status(
    client: TestClient, customer: dict
) -> None:
    appointment = client.post(BASE, json=appointment_payload(customer["id"])).json()

    response = client.patch(f"{BASE}/{appointment['id']}/status", json={"status": "postponed"})

    assert response.status_code == 422


def test_create_appointment_rejects_time_without_timezone(
    client: TestClient, customer: dict
) -> None:
    payload = appointment_payload(customer["id"]) | {"scheduled_at": "2030-01-15T10:00:00"}

    response = client.post(BASE, json=payload)

    assert response.status_code == 422


def test_create_appointment_requires_title(client: TestClient, customer: dict) -> None:
    payload = appointment_payload(customer["id"])
    del payload["title"]

    response = client.post(BASE, json=payload)

    assert response.status_code == 422


def test_create_appointment_for_missing_customer_returns_404(client: TestClient) -> None:
    response = client.post(BASE, json=appointment_payload(9999))

    assert response.status_code == 404


def test_get_missing_appointment_returns_404(client: TestClient) -> None:
    response = client.get(f"{BASE}/9999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Appointment with id 9999 not found"}


def test_change_status_of_missing_appointment_returns_404(client: TestClient) -> None:
    response = client.patch(f"{BASE}/9999/status", json={"status": "cancelled"})

    assert response.status_code == 404
