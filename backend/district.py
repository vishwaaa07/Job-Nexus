from requirements import role_requirements


def build_plan(where, roles):
    rows = []
    for role in roles:
        result = role_requirements(role, where)
        top = sorted(result["requirements"], key=lambda item: -(item["share"] or 0))[:6]
        rows.append({
            "role": result["role"],
            "source": result["source"],
            "as_of": result["as_of"],
            "postings": result["n_postings"],
            "total_known": result["total_known"],
            "sample_size": result["sample_size"],
            "skills": [{"name": item["skill_name"], "share": item["share"]} for item in top],
            "note": result["note"],
        })
    return rows
