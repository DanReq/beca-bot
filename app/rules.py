import re
from typing import List, Optional


DOCUMENT_KEYWORDS = {
    "identificacion": ["ine", "identificación", "identificacion", "pasaporte"],
    "historial_academico": ["historial académico", "historial academico", "kardex", "transcript"],
    "comprobante_inscripcion": ["comprobante de inscripción", "comprobante de inscripcion"],
    "cv": ["cv", "currículum", "curriculum", "resume"],
    "carta_motivos": ["carta de motivos", "motivation letter", "statement of purpose"],
    "certificado_idioma": ["toefl", "ielts", "certificado de idioma", "english certificate"],
    "ensayo": ["ensayo", "essay"],
    "recomendacion": ["carta de recomendación", "carta de recomendacion", "recommendation letter"]
}


def extract_deadline(text: str) -> Optional[str]:
    # Búsqueda muy simple; luego la puedes mejorar
    patterns = [
        r"(\d{1,2}/\d{1,2}/\d{4})",
        r"(\d{1,2}-\d{1,2}-\d{4})",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(1)
    return None


def extract_required_documents(text: str) -> List[str]:
    text_lower = text.lower()
    found = []

    for normalized_name, keywords in DOCUMENT_KEYWORDS.items():
        if any(keyword in text_lower for keyword in keywords):
            found.append(normalized_name)

    return found


def infer_requirements(text: str) -> List[str]:
    text_lower = text.lower()
    requirements = []

    if "promedio mínimo" in text_lower or "promedio minimo" in text_lower:
        requirements.append("Tiene requisito de promedio mínimo")

    if "universidad" in text_lower or "institución" in text_lower or "institucion" in text_lower:
        requirements.append("Requiere información de institución educativa")

    if "edad" in text_lower:
        requirements.append("Tiene restricción o criterio de edad")

    if "inglés" in text_lower or "ingles" in text_lower or "toefl" in text_lower or "ielts" in text_lower:
        requirements.append("Puede requerir nivel de idioma")

    return requirements


def infer_restrictions(text: str) -> List[str]:
    text_lower = text.lower()
    restrictions = []

    if "solo" in text_lower:
        restrictions.append("La convocatoria contiene restricciones explícitas")
    if "exclusivamente" in text_lower:
        restrictions.append("La convocatoria parece estar limitada a ciertos perfiles")
    if "no podrán participar" in text_lower or "no podran participar" in text_lower:
        restrictions.append("La convocatoria define exclusiones claras")

    return restrictions


def normalize_documents(docs: List[str]) -> List[str]:
    normalized = []
    docs_lower = [d.lower() for d in docs]

    for normalized_name, keywords in DOCUMENT_KEYWORDS.items():
        if any(any(keyword in doc for keyword in keywords) for doc in docs_lower):
            normalized.append(normalized_name)

    return normalized