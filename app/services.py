from app.schemas import (
    StudentProfile,
    CallAnalysis,
    EligibilityResult,
    ChecklistResult,
    ActionPlanResult,
)
from app.rules import (
    extract_deadline,
    extract_required_documents,
    infer_requirements,
    infer_restrictions,
    normalize_documents,
)


def analyze_call(call_text: str) -> CallAnalysis:
    requirements = infer_requirements(call_text)
    required_documents = extract_required_documents(call_text)
    restrictions = infer_restrictions(call_text)
    deadline = extract_deadline(call_text)

    return CallAnalysis(
        program_name="Convocatoria analizada",
        requirements=requirements,
        required_documents=required_documents,
        deadline=deadline,
        benefits=[],
        restrictions=restrictions,
        notes=["Análisis preliminar generado automáticamente."]
    )


def evaluate_eligibility(call_analysis: CallAnalysis, student: StudentProfile) -> EligibilityResult:
    reasons = []

    if student.gpa is None:
        return EligibilityResult(
            status="informacion_insuficiente",
            reasons=["No se proporcionó el promedio del estudiante."]
        )

    status = "apto"

    # Regla demo: si parece haber requisito de promedio y el promedio es bajo
    if any("promedio" in r.lower() for r in call_analysis.requirements):
        if student.gpa < 8.0:
            status = "no_apto"
            reasons.append("El promedio reportado parece bajo para una convocatoria con requisito de promedio.")
        elif 8.0 <= student.gpa < 8.5:
            status = "apto_con_observaciones"
            reasons.append("El promedio podría estar en un rango límite según la convocatoria.")

    if any("idioma" in r.lower() for r in call_analysis.requirements):
        if not student.english_level:
            status = "apto_con_observaciones" if status == "apto" else status
            reasons.append("No se proporcionó nivel de idioma y la convocatoria podría requerirlo.")

    if not reasons:
        reasons.append("El perfil cumple preliminarmente con las condiciones básicas detectadas.")

    return EligibilityResult(status=status, reasons=reasons)


def generate_checklist(call_analysis: CallAnalysis, student: StudentProfile) -> ChecklistResult:
    required_docs = call_analysis.required_documents
    available_docs = normalize_documents(student.available_documents)

    missing_docs = [doc for doc in required_docs if doc not in available_docs]
    urgent_docs = missing_docs[:3]

    return ChecklistResult(
        required_documents=required_docs,
        available_documents=available_docs,
        missing_documents=missing_docs,
        urgent_documents=urgent_docs
    )


def build_action_plan(
    eligibility: EligibilityResult,
    checklist: ChecklistResult,
    call_analysis: CallAnalysis
) -> ActionPlanResult:
    next_steps = []
    risk_flags = []
    priority = "media"

    if checklist.missing_documents:
        next_steps.append("Reunir los documentos faltantes prioritarios.")
        risk_flags.append("Faltan documentos requeridos.")

    if call_analysis.deadline:
        next_steps.append(f"Confirmar que puedes completar el trámite antes de la fecha límite: {call_analysis.deadline}.")
        priority = "alta"

    if eligibility.status == "no_apto":
        next_steps.append("Verificar si existe una excepción o una convocatoria alternativa.")
        risk_flags.append("La elegibilidad preliminar es desfavorable.")
        priority = "alta"

    elif eligibility.status == "apto_con_observaciones":
        next_steps.append("Revisar cuidadosamente los criterios pendientes antes de aplicar.")
        risk_flags.append("Existen observaciones que podrían afectar la postulación.")
        priority = "alta"

    elif eligibility.status == "apto":
        next_steps.append("Preparar y revisar la documentación final antes del envío.")
        next_steps.append("Validar requisitos finales directamente contra la convocatoria oficial.")

    if not next_steps:
        next_steps.append("Completar la información faltante para evaluar mejor la convocatoria.")

    return ActionPlanResult(
        next_steps=next_steps,
        risk_flags=risk_flags,
        priority=priority
    )