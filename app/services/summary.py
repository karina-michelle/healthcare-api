import anthropic
import openai
from google import genai

from app.config import Settings


class SummaryServiceError(Exception):
    """Raised when summary generation fails or is not configured."""

    pass


def generate_summary(prompt: str, settings: Settings) -> str:
    """Generate summary using first available LLM provider."""
    if settings.gemini_api_key:
        client = genai.Client(api_key=settings.gemini_api_key)
        response = client.models.generate_content(
            model="gemini-2.5-flash", contents=prompt
        )
        if not response.text:
            raise SummaryServiceError("Empty response from Gemini API")
        return response.text

    if settings.openai_api_key:
        client = openai.OpenAI(api_key=settings.openai_api_key)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
        )
        if not response.choices or not response.choices[0].message.content:
            raise SummaryServiceError("Empty response from OpenAI API")
        return response.choices[0].message.content

    if settings.anthropic_api_key:
        client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
        )
        if not response.content or not response.content[0].text:
            raise SummaryServiceError("Empty response from Anthropic API")
        return response.content[0].text

    raise SummaryServiceError(
        "Summary generation not configured. Set GEMINI_API_KEY, OPENAI_API_KEY, or ANTHROPIC_API_KEY."
    )
