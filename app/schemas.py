from typing import List, Optional, Literal
from pydantic import BaseModel, Field


class StudentProfile(BaseModel):
    full_name: Optional[str] = None
    age: Optional[int] = None
    nationality: Optional[str] = None
    university: Optional[str] = None
    degree_level: Optional[str] = None
    major: Optional[str] = None
    gpa: Optional[float] = None
    english_level: Optional[str] = None
    available_documents: List[str] = Field(default_factory=list)


class BecaBotRequest(BaseModel):
    call_text: str
    student_profile: StudentProfile


class CallAnalysis(BaseModel):
    program_name: Optional[str] = None
    requirements: List[str]
    required_documents: List[str]
    deadline: Optional[str] = None
    benefits: List[str]
    restrictions: List[str]
    notes: List[str]


class EligibilityResult(BaseModel):
    status: Literal[
        "apto",
        "apto_con_observaciones",
        "no_apto",
        "informacion_insuficiente"
    ]
    reasons: List[str]


class ChecklistResult(BaseModel):
    required_documents: List[str]
    available_documents: List[str]
    missing_documents: List[str]
    urgent_documents: List[str]


class ActionPlanResult(BaseModel):
    next_steps: List[str]
    risk_flags: List[str]
    priority: Literal["alta", "media", "baja"]


class BecaBotResponse(BaseModel):
    analysis: CallAnalysis
    eligibility: EligibilityResult
    checklist: ChecklistResult
    action_plan: ActionPlanResult