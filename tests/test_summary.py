from unittest.mock import MagicMock, patch

from app.config import Settings


def test_get_summary_patient_not_found(client):
    response = client.get("/patients/NONEXISTENT/summary")
    assert response.status_code == 404
    assert "Patient not found" in response.json()["detail"]


def test_get_summary_no_notes(client, sample_patient):
    response = client.get(f"/patients/{sample_patient.mrn}/summary")
    assert response.status_code == 404
    assert "No notes found" in response.json()["detail"]


def test_get_summary_no_api_key(client, sample_patient, sample_note):
    # Default test settings have no API keys
    with patch("app.routers.patients.get_settings") as mock_settings:
        mock_settings.return_value = Settings(
            database_url="sqlite:///:memory:",
            secret_key="test",
            gemini_api_key=None,
            openai_api_key=None,
            anthropic_api_key=None,
        )
        response = client.get(f"/patients/{sample_patient.mrn}/summary")
        assert response.status_code == 503
        assert "not configured" in response.json()["detail"]


def test_get_summary_success(client, sample_patient, sample_note):
    mock_response = MagicMock()
    mock_response.text = "Patient has headache. Recommend rest."

    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = mock_response

    with patch("app.routers.patients.get_settings") as mock_settings:
        mock_settings.return_value = Settings(
            database_url="sqlite:///:memory:",
            secret_key="test",
            gemini_api_key="fake-key",
            openai_api_key=None,
            anthropic_api_key=None,
        )
        with patch("app.services.summary.genai.Client", return_value=mock_client):
            response = client.get(f"/patients/{sample_patient.mrn}/summary")

    assert response.status_code == 200
    data = response.json()
    assert "patient_header" in data
    assert data["patient_header"]["mrn"] == sample_patient.mrn
    assert data["patient_header"]["first_name"] == sample_patient.first_name
    assert data["patient_header"]["last_name"] == sample_patient.last_name
    assert "summary" in data
    assert data["summary"] == "Patient has headache. Recommend rest."
