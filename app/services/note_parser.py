import re
from datetime import date


def extract_encounter_date(content: str) -> date | None:
    """Extract date from 'Encounter Date: YYYY-MM-DD' in note content.

    Returns:
        date object if found and valid, None otherwise
    """
    match = re.search(r"Encounter Date:\s*(\d{4}-\d{2}-\d{2})", content)
    if match:
        try:
            return date.fromisoformat(match.group(1))
        except ValueError:
            return None
    return None
