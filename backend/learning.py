from llm_client import ask_json

TOPICS_SCHEMA = {
    "type": "object",
    "properties": {"plans": {"type": "array", "items": {"type": "object", "properties": {"skill": {"type": "string"}, "topics": {"type": "array", "items": {"type": "string"}}}, "required": ["skill", "topics"]}}},
    "required": ["plans"],
}
ROLES_SCHEMA = {
    "type": "object",
    "properties": {"roles": {"type": "array", "items": {"type": "object", "properties": {"role": {"type": "string"}, "reason": {"type": "string"}}, "required": ["role", "reason"]}}},
    "required": ["roles"],
}


def study_topics(role_name, skill_names, section="candidate"):
    if not skill_names:
        return []
    if section == "institute":
        prompt = (
            f"A course designer is updating a syllabus for the role of {role_name}. "
            "For each missing skill below, suggest 3 to 5 specific syllabus topics "
            "that could be added to teach that skill. Make the topics suitable as "
            "module or lesson titles, ordered from foundational to applied. "
            f"Use the skill names exactly as given.\nMissing skills: {', '.join(skill_names)}"
        )
    else:
        prompt = (
            f"A person wants to work as a {role_name}. For each skill below, "
            "list 3 to 5 specific study topics in the order they should be learned. "
            f"Use the skill names exactly as given.\nSkills: {', '.join(skill_names)}"
        )
    answer = ask_json(prompt, TOPICS_SCHEMA)
    plans = answer.get("plans", []) if isinstance(answer, dict) else []
    return [
        {"skill": plan["skill"], "topics": [str(topic) for topic in plan.get("topics", [])][:5]}
        for plan in plans if isinstance(plan, dict) and plan.get("skill") in skill_names
    ]


def suggest_roles(skill_names):
    if not skill_names:
        return []
    prompt = f"A person has these skills: {', '.join(skill_names)}. Suggest up to 5 common job titles, from any field, they could apply for. Give a one-sentence reason for each."
    answer = ask_json(prompt, ROLES_SCHEMA)
    roles = answer.get("roles", []) if isinstance(answer, dict) else []
    return [{"role": str(item["role"]).strip()[:80], "reason": str(item.get("reason", "")).strip()[:160]} for item in roles if isinstance(item, dict) and str(item.get("role", "")).strip()][:5]
