def test_create_patient_and_first_check(client):
    response = client.post(
        "/api/patients",
        json={
            "full_name": "Aman Sharma",
            "date_of_birth": "1992-04-18",
            "email": "aman.sharma@example.com",
            "glucose": 92,
            "haemoglobin": 14.2,
            "cholesterol": 168,
        },
    )
    assert response.status_code == 201
    body = response.json()
    assert body["patient"]["email"] == "aman.sharma@example.com"
    assert body["health_check"]["risk_category"] in {"Low", "Moderate", "High"}


def test_append_history_and_list(client):
    client.post(
        "/api/patients",
        json={
            "full_name": "Priya Singh",
            "date_of_birth": "1987-11-03",
            "email": "priya.singh@example.com",
            "glucose": 148,
            "haemoglobin": 11.3,
            "cholesterol": 225,
        },
    )
    response = client.post(
        "/api/patients/priya.singh@example.com/health-checks",
        json={"glucose": 118, "haemoglobin": 12.1, "cholesterol": 210},
    )
    assert response.status_code == 200
    history = client.get("/api/health-checks")
    assert history.status_code == 200
    assert len(history.json()) == 2


def test_edit_and_delete_health_check(client):
    created = client.post(
        "/api/patients",
        json={
            "full_name": "Rahul Verma",
            "date_of_birth": "1979-08-25",
            "email": "rahul.verma@example.com",
            "glucose": 242,
            "haemoglobin": 7.8,
            "cholesterol": 312,
        },
    ).json()
    check_id = created["health_check"]["id"]
    update = client.put(f"/api/health-checks/{check_id}", json={"glucose": 200, "haemoglobin": 8.2, "cholesterol": 290})
    assert update.status_code == 200
    deleted = client.delete(f"/api/health-checks/{check_id}")
    assert deleted.status_code == 204

