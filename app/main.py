from fastapi import FastAPI
from app.schemas import BecaBotRequest, BecaBotResponse
from app.services import (
    analyze_call,
    evaluate_eligibility,
    generate_checklist,
    build_action_plan,
)

app = FastAPI(
    title="BecaBot Service",
    version="1.0.0",
    description="Microservicio REST para analizar convocatorias y evaluar elegibilidad preliminar."
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/becabot/process", response_model=BecaBotResponse)
def process_becabot(payload: BecaBotRequest):
    analysis = analyze_call(payload.call_text)
    eligibility = evaluate_eligibility(analysis, payload.student_profile)
    checklist = generate_checklist(analysis, payload.student_profile)
    action_plan = build_action_plan(eligibility, checklist, analysis)

    return BecaBotResponse(
        analysis=analysis,
        eligibility=eligibility,
        checklist=checklist,
        action_plan=action_plan
    )