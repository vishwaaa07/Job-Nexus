from flask import Flask, jsonify, request
from flask_cors import CORS

from comparison import compare
from config import LLM_MODEL
from district import build_plan
from document_reader import read_upload
from learning import study_topics, suggest_roles
from llm_client import LLMUnavailable, is_ready
from matching import match_skills
from requirements import clean_role, role_requirements
from skill_extractor import suggest

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 6 * 1024 * 1024
CORS(app, resources={r"/api/*": {"origins": ["http://localhost:5173", "http://127.0.0.1:5173"]}})

SECTIONS = {"candidate", "institute"}


def clean_names(values, limit=40):
    names = [str(value).strip()[:80] for value in (values or []) if str(value).strip()]
    return names[:limit]


def failure(error):
    if isinstance(error, LLMUnavailable):
        return jsonify({"error": str(error)}), 503
    return jsonify({"error": str(error)}), 400


@app.get("/api/health")
def health():
    return jsonify({"ok": True, "model_ready": is_ready(), "model_name": LLM_MODEL})


@app.get("/api/bootstrap")
def bootstrap():
    return jsonify({"ok": True})


@app.post("/api/extract")
def extract():
    json_body = request.get_json(silent=True) or {}
    section = request.form.get("section") if request.files else json_body.get("section")
    if section not in SECTIONS:
        return jsonify({"error": "Choose Candidate or Institute before reviewing text."}), 400
    try:
        if request.files:
            upload = request.files.get("document")
            if not upload:
                return jsonify({"error": "Choose a document first."}), 400
            text = read_upload(upload)
        else:
            text = (json_body.get("text") or "")[:30000]
        suggestions, status = suggest(text, section)
        return jsonify({"suggestions": suggestions, "status": status, "text_characters": len(text), "text": text})
    except (LLMUnavailable, ValueError) as error:
        return failure(error)
    except Exception:
        app.logger.exception("Document review failed")
        return jsonify({"error": "We could not read this document. Try pasting its text or use another file."}), 400


@app.post("/api/roles/suggest")
def roles_suggest():
    names = clean_names((request.get_json(silent=True) or {}).get("skills"))
    try:
        return jsonify({"roles": suggest_roles(names)})
    except LLMUnavailable as error:
        return failure(error)


@app.post("/api/compare")
def compare_inputs():
    body = request.get_json(silent=True) or {}
    section = body.get("section")
    role = clean_role(body.get("role") or "")
    if section not in SECTIONS:
        return jsonify({"error": "Choose Candidate or Institute before comparing."}), 400
    if len(role) < 2:
        return jsonify({"error": "Type a target role first."}), 400
    submitted = [
        {"name": str(item.get("name", "")).strip()[:80]}
        for item in (body.get("skills") or [])[:40] if isinstance(item, dict) and str(item.get("name", "")).strip()
    ]
    if not submitted:
        return jsonify({"error": "Add or confirm at least one skill before comparing."}), 400
    course = str(body.get("course") or "").strip()[:80] or None
    try:
        info = role_requirements(role)
        matches = match_skills([item["skill_name"] for item in info["requirements"]], [item["name"] for item in submitted])
        result = compare(info["role"], info["requirements"], matches, section, course)
    except (LLMUnavailable, ValueError) as error:
        return failure(error)
    result["requirements_source"] = info["source"]
    result["requirements_note"] = (
        f"Based on {info['sample_size']} job postings, {info['as_of']}" if info["source"] == "live" else f"Based on the model's general knowledge, not job postings. Reason: {info.get('note') or 'unknown'}"
    )
    return jsonify(result)


@app.post("/api/study-topics")
def study_topics_view():
    body = request.get_json(silent=True) or {}
    section = body.get("section", "candidate")
    if section not in SECTIONS:
        return jsonify({"error": "Choose Candidate or Institute before requesting topics."}), 400
    role = clean_role(body.get("role") or "")
    if len(role) < 2:
        return jsonify({"error": "Type a target role first."}), 400
    try:
        return jsonify({"plans": study_topics(role, clean_names(body.get("skills"), 8), section)})
    except LLMUnavailable as error:
        return failure(error)


@app.post("/api/district-plan")
def district_plan_view():
    body = request.get_json(silent=True) or {}
    where = " ".join(str(body.get("where") or "").split())[:60]
    roles = [clean_role(role) for role in (body.get("roles") or []) if clean_role(role)][:4]
    if not where or not roles:
        return jsonify({"error": "Enter a district and at least one role."}), 400
    try:
        return jsonify({"where": where, "rows": build_plan(where, roles)})
    except (LLMUnavailable, ValueError) as error:
        return failure(error)


@app.errorhandler(413)
def file_too_large(_error):
    return jsonify({"error": "Please choose a document smaller than 6 MB."}), 413
