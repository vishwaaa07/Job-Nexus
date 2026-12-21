LEVEL_LABELS = {1: "Beginner", 2: "Basic", 3: "Intermediate", 4: "Advanced"}


def compare(role, requirements, submitted, matches, section, course_name=None):
    levels = {item["name"]: item.get("level") for item in submitted}
    owner = "the skills you confirmed" if section == "candidate" else "the skills the course covers"
    aligned, gaps, unknown = [], [], []
    for requirement in requirements:
        skill = matches.get(requirement["skill_name"])
        required = requirement["required_level"]
        base = {
            "skill_id": requirement["skill_id"], "skill_name": requirement["skill_name"], "required_level": required,
            "required_label": LEVEL_LABELS[required], "importance": requirement["importance"], "share": requirement["share"],
        }
        if skill is None:
            gaps.append({**base, "confirmed_level": None, "confirmed_label": "Not listed", "gap": required, "reason": f"{requirement['skill_name']} is not among {owner}."})
            continue
        level = levels.get(skill)
        if level is None:
            unknown.append({**base, "message": f"Matched to {skill}. Confirm the level or gather evidence."})
        elif not isinstance(level, int) or not 1 <= level <= 4:
            raise ValueError("Levels must be Unknown or an integer from 1 to 4.")
        elif level >= required:
            aligned.append({**base, "confirmed_level": level, "confirmed_label": LEVEL_LABELS[level], "reason": f"{skill} at {LEVEL_LABELS[level].lower()} level meets the basic requirement."})
        else:
            gaps.append({**base, "confirmed_level": level, "confirmed_label": LEVEL_LABELS[level], "gap": required - level, "reason": f"{skill} is at {LEVEL_LABELS[level].lower()} level, below the basic requirement."})
    total = len(requirements)
    return {
        "section": section, "role": role, "course": course_name, "aligned": aligned, "gaps": gaps, "unknown": unknown,
        "aligned_count": len(aligned), "gap_count": len(gaps), "unknown_count": len(unknown), "total_requirements": total,
        "alignment_percent": round(len(aligned) / total * 100) if total else 0, "next_steps": build_next_steps(gaps, unknown, section),
    }


def build_next_steps(gaps, unknown, section):
    steps = []
    for item in gaps:
        action = f"Practice {item['skill_name']} with a small, real example." if section == "candidate" else f"Consider a practical {item['skill_name']} activity in the course."
        steps.append({"skill_name": item["skill_name"], "action": action, "reason": item["reason"]})
    for item in unknown:
        action = f"Confirm {item['skill_name']} with an example or assessment." if section == "candidate" else f"Check whether {item['skill_name']} is taught and where learners practise it."
        steps.append({"skill_name": item["skill_name"], "action": action, "reason": item["message"]})
    return steps
