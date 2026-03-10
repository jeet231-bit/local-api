from typing import Dict, Any, List

REQUIRED_FIELDS = {
    "stock": ["symbol", "exchange", "fields"],
    # Add more entity types and their required fields as needed
}

CLARIFICATION_QUESTIONS = {
    "stock": {
        "symbol": "Which stock symbol do you want?",
        "exchange": "Which exchange? (e.g., NSE or BSE)",
        "fields": "What fields do you need? (e.g., price, change, volume)"
    },
    # Add more entity types and their questions as needed
}

def find_missing_fields(intent: Dict[str, Any]) -> List[str]:
    entity_type = intent.get("entity_type")
    if not entity_type or entity_type not in REQUIRED_FIELDS:
        return []
    missing = []
    for field in REQUIRED_FIELDS[entity_type]:
        if not intent.get(field):
            missing.append(field)
    return missing

def clarification_questions(intent: Dict[str, Any]) -> List[str]:
    entity_type = intent.get("entity_type")
    missing = find_missing_fields(intent)
    if not entity_type or entity_type not in CLARIFICATION_QUESTIONS:
        return []
    return [CLARIFICATION_QUESTIONS[entity_type][field] for field in missing if field in CLARIFICATION_QUESTIONS[entity_type]]
