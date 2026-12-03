from typing import TypedDict


class IncidentState(TypedDict):
    incident: str
    classification: str
    root_cause: str
    recommendation: str