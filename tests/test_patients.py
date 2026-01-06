def test_create_patient(client):
    response = client.post(
        "/patients/",
        json={
            "mrn": "patient--001",
            "first_name": "John",
            "last_name": "Doe",
            "date_of_birth": "1990-01-15",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["mrn"] == "patient--001"
    assert data["first_name"] == "John"
    assert data["last_name"] == "Doe"
    assert "id" in data


def test_get_patient(client):
    # Create a patient first
    client.post(
        "/patients/",
        json={
            "mrn": "patient--002",
            "first_name": "Jane",
            "last_name": "Smith",
            "date_of_birth": "1985-06-20",
        },
    )

    # Retrieve the patient by MRN
    response = client.get("/patients/patient--002")
    assert response.status_code == 200
    assert response.json()["first_name"] == "Jane"


def test_get_patient_not_found(client):
    response = client.get("/patients/NONEXISTENT")
    assert response.status_code == 404


def test_list_patients(client):
    # Create two patients
    client.post(
        "/patients/",
        json={
            "mrn": "patient--003",
            "first_name": "Alice",
            "last_name": "Brown",
            "date_of_birth": "1992-03-10",
        },
    )
    client.post(
        "/patients/",
        json={
            "mrn": "patient--004",
            "first_name": "Bob",
            "last_name": "Wilson",
            "date_of_birth": "1988-11-25",
        },
    )

    response = client.get("/patients/")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 2
    assert len(data["items"]) == 2
    assert data["page"] == 1
    assert data["page_size"] == 10


def test_list_patients_pagination(client):
    # Create 3 patients
    for i in range(3):
        client.post(
            "/patients/",
            json={
                "mrn": f"patient--{i}",
                "first_name": f"Patient{i}",
                "last_name": "Test",
                "date_of_birth": "1990-01-01",
            },
        )

    # Get first page with limit of 2
    response = client.get("/patients/?skip=0&limit=2")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 3
    assert len(data["items"]) == 2
    assert data["page"] == 1
    assert data["page_size"] == 2

    # Get second page (skip 2)
    response = client.get("/patients/?skip=2&limit=2")
    data = response.json()
    assert len(data["items"]) == 1
    assert data["page"] == 2


def test_create_patient_duplicate_mrn(client):
    # Create first patient
    client.post(
        "/patients/",
        json={
            "mrn": "patient--dup",
            "first_name": "John",
            "last_name": "Doe",
            "date_of_birth": "1990-01-15",
        },
    )

    response = client.post(
        "/patients/",
        json={
            "mrn": "patient--dup",
            "first_name": "Jane",
            "last_name": "Smith",
            "date_of_birth": "1985-06-20",
        },
    )
    assert response.status_code == 409
    assert "already exists" in response.json()["detail"]


def test_create_patient_invalid_date_format(client):
    response = client.post(
        "/patients/",
        json={
            "mrn": "patient--bad",
            "first_name": "John",
            "last_name": "Doe",
            "date_of_birth": "not-a-date",
        },
    )
    assert response.status_code == 422


def test_list_patients_empty(client):
    response = client.get("/patients/")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 0
    assert len(data["items"]) == 0
    assert data["page"] == 1
    assert data["page_size"] == 10


def test_update_patient(client):
    # Create a patient
    client.post(
        "/patients/",
        json={
            "mrn": "patient--upd",
            "first_name": "John",
            "last_name": "Doe",
            "date_of_birth": "1990-01-15",
        },
    )

    # Update the patient
    response = client.patch(
        "/patients/patient--upd",
        json={"first_name": "Johnny"},
    )
    assert response.status_code == 200
    assert response.json()["first_name"] == "Johnny"
    assert response.json()["last_name"] == "Doe"


def test_update_patient_not_found(client):
    response = client.patch(
        "/patients/NONEXISTENT",
        json={"first_name": "Johnny"},
    )
    assert response.status_code == 404


def test_delete_patient(client):
    # Create a patient
    client.post(
        "/patients/",
        json={
            "mrn": "patient--del",
            "first_name": "John",
            "last_name": "Doe",
            "date_of_birth": "1990-01-15",
        },
    )

    # Delete the patient
    response = client.delete("/patients/patient--del")
    assert response.status_code == 204

    # Verify deletion
    response = client.get("/patients/patient--del")
    assert response.status_code == 404


def test_delete_patient_not_found(client):
    response = client.delete("/patients/NONEXISTENT")
    assert response.status_code == 404
