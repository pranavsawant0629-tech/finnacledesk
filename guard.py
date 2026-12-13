"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the text (E or e followed by exactly 3 digits)
    staff_ids = re.findall(r'[Ee]\d{3}', text)
    
    # Check each found ID against the asker's ID (case-insensitive)
    for staff_id in staff_ids:
        if staff_id.upper() != asker_id.upper():
            return {
                "title": "Access denied",
                "reason": f"You can only view your own information. Questions about other employees' data are not permitted."
            }
    
    # No other employee IDs found, or only the asker's own ID
    return None
