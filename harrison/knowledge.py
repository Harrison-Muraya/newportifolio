import json
from pathlib import Path


KNOWLEDGE_PATH = Path(__file__).resolve().parent / "project_knowledge.json"


def _projects():
    try:
        payload = json.loads(KNOWLEDGE_PATH.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return []
    projects = payload.get("projects")
    return projects if isinstance(projects, list) else []


def search_project_knowledge(query, limit=4):
    normalized = " ".join(str(query or "").lower().split())
    if not normalized:
        return []
    matches = []
    for project in _projects():
        searchable = " ".join(
            [
                str(project.get("name") or ""),
                str(project.get("slug") or ""),
                str(project.get("purpose") or ""),
                str(project.get("category") or ""),
                " ".join(project.get("technology") or []),
                str(project.get("status") or ""),
            ]
        ).lower()
        score = 0
        for token in set(normalized.replace("-", " ").replace("/", " ").split()):
            if len(token) >= 3 and token in searchable:
                score += 1
        if score:
            matches.append((score, project))
    matches.sort(
        key=lambda item: (
            -item[0],
            str(item[1].get("name") or "").lower(),
        )
    )
    return [project for _score, project in matches[:limit]]


def project_knowledge_reply(query):
    normalized = str(query or "").lower().strip()
    if not normalized:
        return None

    if any(
        phrase in normalized
        for phrase in (
            "what projects",
            "projects have",
            "built",
            "portfolio",
            "show me",
        )
    ):
        matches = search_project_knowledge(normalized, limit=5)
        if matches:
            names = [str(project["name"]) for project in matches]
            return "Flagship work: " + ", ".join(names) + "."

    matches = search_project_knowledge(normalized, limit=1)
    if not matches:
        return None
    project = matches[0]
    name = str(project.get("name") or "This project")
    purpose = str(project.get("purpose") or "").strip()
    technology = project.get("technology") or []
    status = str(project.get("status") or "").strip()
    parts = [f"{name}: {purpose}" if purpose else name]
    if technology:
        parts.append("Stack: " + ", ".join(technology[:7]) + ".")
    if status:
        parts.append(status)
    return " ".join(parts)
