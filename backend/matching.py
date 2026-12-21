from llm_client import ask_json

SCHEMA = {
    "type": "object",
    "properties": {"matches": {"type": "array", "items": {"type": "object", "properties": {"requirement": {"type": "string"}, "skill": {"type": "string"}}, "required": ["requirement", "skill"]}}},
    "required": ["matches"],
}


def match_skills(requirement_names, skill_names):
    if not skill_names:
        return {}
    prompt = (
        "For each REQUIREMENT, pick the one SKILL from the list that clearly covers it (the same skill or a close synonym). "
        "Use an empty string when no skill covers it. Copy names exactly as given.\n\n"
        "REQUIREMENTS:\n" + "\n".join(requirement_names) + "\n\nSKILLS:\n" + "\n".join(skill_names)
    )
    answer = ask_json(prompt, SCHEMA)
    items = answer.get("matches", []) if isinstance(answer, dict) else []
    wanted, valid = set(requirement_names), set(skill_names)
    return {item["requirement"]: item["skill"] for item in items if isinstance(item, dict) and item.get("requirement") in wanted and item.get("skill") in valid}
