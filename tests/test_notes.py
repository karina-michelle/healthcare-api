import io
from uuid import uuid4


def test_upload_note_with_content(client, sample_patient):
    response = client.post(
        f"/notes/upload/{sample_patient.mrn}",
        data={
            "content": "SOAP Note - Encounter Date: 2024-02-20\nPatient presents with cough.",
            "note_type": "encounter",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["note_type"] == "encounter"
    assert data["patient_id"] == str(sample_patient.id)
    assert "2024-02-20" in data["note_date"]


def test_upload_note_with_file(client, sample_patient):
    file_content = b"SOAP Note - Encounter Date: 2024-03-15\nPatient reports back pain."
    response = client.post(
        f"/notes/upload/{sample_patient.mrn}",
        files={"file": ("note.txt", io.BytesIO(file_content), "text/plain")},
        data={"note_type": "encounter"},
    )
    assert response.status_code == 201
    data = response.json()
    assert "2024-03-15" in data["note_date"]


def test_upload_note_patient_not_found(client):
    response = client.post(
        "/notes/upload/NONEXISTENT",
        data={
            "content": "SOAP Note - Encounter Date: 2024-02-20\nPatient presents.",
            "note_type": "encounter",
        },
    )
    assert response.status_code == 404
    assert "Patient not found" in response.json()["detail"]


def test_upload_note_no_content_or_file(client, sample_patient):
    response = client.post(
        f"/notes/upload/{sample_patient.mrn}",
        data={"note_type": "encounter"},
    )
    assert response.status_code == 400
    assert "Either file or content must be provided" in response.json()["detail"]


def test_upload_note_missing_encounter_date(client, sample_patient):
    response = client.post(
        f"/notes/upload/{sample_patient.mrn}",
        data={
            "content": "Patient presents with headache. No date specified.",
            "note_type": "encounter",
        },
    )
    assert response.status_code == 400
    assert "Encounter Date" in response.json()["detail"]


def test_list_notes_all(client, sample_patient, sample_note):
    response = client.get("/notes/")
    assert response.status_code == 200
    data = response.json()
    # Now returns paginated response
    assert "items" in data
    assert "total" in data
    assert data["total"] >= 1
    assert len(data["items"]) >= 1
    assert data["items"][0]["id"] == str(sample_note.id)


def test_list_notes_by_patient(client, sample_patient, sample_note):
    response = client.get(f"/notes/?patient_mrn={sample_patient.mrn}")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert len(data["items"]) == 1
    assert data["items"][0]["patient_id"] == str(sample_patient.id)


def test_list_notes_patient_not_found(client):
    # When filtering by non-existent patient, returns empty paginated response
    response = client.get("/notes/?patient_mrn=NONEXISTENT")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 0
    assert data["items"] == []


def test_delete_note(client, sample_note):
    response = client.delete(f"/notes/{sample_note.id}")
    assert response.status_code == 204


def test_delete_note_not_found(client):
    # Use a valid UUID that doesn't exist
    fake_uuid = str(uuid4())
    response = client.delete(f"/notes/{fake_uuid}")
    assert response.status_code == 404
