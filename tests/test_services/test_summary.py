from unittest.mock import MagicMock, patch

import pytest

from app.services.summary import SummaryServiceError, generate_summary


def test_generate_summary_no_api_key(settings_no_api_key):
    with pytest.raises(SummaryServiceError) as exc_info:
        generate_summary("test prompt", settings_no_api_key)
    assert "not configured" in str(exc_info.value)


def test_generate_summary_with_gemini(settings_with_gemini):
    mock_response = MagicMock()
    mock_response.text = "This is a summary from Gemini."

    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = mock_response

    with patch("app.services.summary.genai.Client", return_value=mock_client):
        result = generate_summary("test prompt", settings_with_gemini)

    assert result == "This is a summary from Gemini."
    mock_client.models.generate_content.assert_called_once_with(
        model="gemini-2.5-flash", contents="test prompt"
    )


def test_generate_summary_with_openai(settings_with_openai):
    mock_message = MagicMock()
    mock_message.content = "This is a summary from OpenAI."

    mock_choice = MagicMock()
    mock_choice.message = mock_message

    mock_response = MagicMock()
    mock_response.choices = [mock_choice]

    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = mock_response

    with patch("app.services.summary.openai.OpenAI", return_value=mock_client):
        result = generate_summary("test prompt", settings_with_openai)

    assert result == "This is a summary from OpenAI."
    mock_client.chat.completions.create.assert_called_once()


def test_generate_summary_with_anthropic(settings_with_anthropic):
    mock_content_block = MagicMock()
    mock_content_block.text = "This is a summary from Anthropic."

    mock_response = MagicMock()
    mock_response.content = [mock_content_block]

    mock_client = MagicMock()
    mock_client.messages.create.return_value = mock_response

    with patch("app.services.summary.anthropic.Anthropic", return_value=mock_client):
        result = generate_summary("test prompt", settings_with_anthropic)

    assert result == "This is a summary from Anthropic."
    mock_client.messages.create.assert_called_once()
