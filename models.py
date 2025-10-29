# models.py
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class Participant(BaseModel):
    name: str
    location: Optional[str] = None
    email: Optional[str] = None

class PerceptionOutput(BaseModel):
    participants: List[Participant] = Field(default_factory=list)
    date: Optional[str] = None
    time_preference: Optional[str] = None
    duration: str = "1 hour(s)"
    meeting_purpose: Optional[str] = None
    timezone_info: Dict[str, str] = Field(default_factory=dict)
    has_specific_date: bool = False
    has_specific_time: bool = False
    needs_clarification: List[str] = Field(default_factory=list)

class ToolCall(BaseModel):
    tool_name: str
    arguments: Dict[str, Any]
    reasoning: str

class DecisionOutput(BaseModel):
    decision_type: str
    question: Optional[str] = None
    tool_name: Optional[str] = None
    parameters: Optional[Dict[str, Any]] = None
    message: Optional[str] = None

class CalendarInviteDetails(BaseModel):
    meeting_title: str
    start_time_utc: str
    end_time_utc: str
    participants: List[Dict[str, Any]]
    meeting_body: str
    organizer_name: str
    organizer_email: str
    location: str
