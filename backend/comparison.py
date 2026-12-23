def compare(role, requirements, matches, section, course_name=None):
    owner = "the skills you confirmed" if section == "candidate" else "the skills the course covers"
    aligned, gaps = [], []
    for requirement in requirements:
        name = requirement["skill_name"]
        base = {
            "skill_id": requirement["skill_id"], "skill_name": name,
            "importance": requirement["importance"], "share": requirement["share"],
        }
        skill = matches.get(name)
        if skill is None:
            gaps.append({**base, "reason": f"{name} is not among {owner}."})
        else:
            aligned.append({**base, "reason": f"Covered by {skill}."})
    total = len(requirements)
    return {
        "section": section, "role": role, "course": course_name, "aligned": aligned, "gaps": gaps,
        "aligned_count": len(aligned), "gap_count": len(gaps), "total_requirements": total,
        "alignment_percent": round(len(aligned) / total * 100) if total else 0,
        "next_steps": build_next_steps(gaps, section),
    }


def build_next_steps(gaps, section):
    steps = []
    for item in gaps:
        name = item["skill_name"]
        action = f"Practice {name} with a small, real example." if section == "candidate" else f"Consider a practical {name} activity in the course."
        steps.append({"skill_name": name, "action": action, "reason": item["reason"]})
    return steps
