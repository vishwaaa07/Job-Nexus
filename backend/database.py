import json
import sqlite3
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
DB_PATH = Path(__file__).resolve().parent / 'instance' / 'skillpath.sqlite3'
CATALOG_PATH = ROOT / 'data' / 'catalog.json'

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute('PRAGMA foreign_keys = ON')
    return connection

def initialize():
    catalog = json.loads(CATALOG_PATH.read_text(encoding='utf-8'))
    with connect() as db:
        db.executescript('\n            CREATE TABLE IF NOT EXISTS skills (\n                id TEXT PRIMARY KEY, name TEXT NOT NULL, description TEXT NOT NULL,\n                aliases TEXT NOT NULL\n            );\n            CREATE TABLE IF NOT EXISTS roles (\n                id TEXT PRIMARY KEY, name TEXT NOT NULL, description TEXT NOT NULL\n            );\n            CREATE TABLE IF NOT EXISTS role_requirements (\n                role_id TEXT NOT NULL REFERENCES roles(id),\n                skill_id TEXT NOT NULL REFERENCES skills(id),\n                required_level INTEGER NOT NULL CHECK(required_level BETWEEN 1 AND 4),\n                importance INTEGER NOT NULL DEFAULT 1,\n                evidence TEXT NOT NULL,\n                source TEXT NOT NULL,\n                PRIMARY KEY(role_id, skill_id)\n            );\n            CREATE TABLE IF NOT EXISTS courses (\n                id TEXT PRIMARY KEY, name TEXT NOT NULL, description TEXT NOT NULL\n            );\n            CREATE TABLE IF NOT EXISTS course_skills (\n                course_id TEXT NOT NULL REFERENCES courses(id),\n                skill_id TEXT NOT NULL REFERENCES skills(id),\n                coverage_level INTEGER NOT NULL CHECK(coverage_level BETWEEN 1 AND 4),\n                evidence TEXT NOT NULL,\n                PRIMARY KEY(course_id, skill_id)\n            );\n            ')
        db.executemany('INSERT OR IGNORE INTO skills(id,name,description,aliases) VALUES(?,?,?,?)', [(s['id'], s['name'], s['description'], json.dumps(s['aliases'])) for s in catalog['skills']])
        db.executemany('INSERT OR IGNORE INTO roles(id,name,description) VALUES(?,?,?)', [(r['id'], r['name'], r['description']) for r in catalog['roles']])
        db.executemany('INSERT OR IGNORE INTO role_requirements(role_id,skill_id,required_level,importance,evidence,source) VALUES(?,?,?,?,?,?)', [(r['id'], q['skill_id'], q['required_level'], q['importance'], q['evidence'], q['source']) for r in catalog['roles'] for q in r['requirements']])
        db.executemany('INSERT OR IGNORE INTO courses(id,name,description) VALUES(?,?,?)', [(c['id'], c['name'], c['description']) for c in catalog['courses']])
        db.executemany('INSERT OR IGNORE INTO course_skills(course_id,skill_id,coverage_level,evidence) VALUES(?,?,?,?)', [(c['id'], s['skill_id'], s['coverage_level'], s['evidence']) for c in catalog['courses'] for s in c['coverage']])

def get_catalog():
    with connect() as db:
        skills = [dict(row) for row in db.execute('SELECT * FROM skills ORDER BY name')]
        for skill in skills:
            skill['aliases'] = json.loads(skill['aliases'])
        roles = []
        for row in db.execute('SELECT * FROM roles ORDER BY name'):
            role = dict(row)
            role['requirements'] = [dict(req) for req in db.execute('SELECT rr.skill_id, s.name AS skill_name, rr.required_level, rr.importance, rr.evidence, rr.source FROM role_requirements rr JOIN skills s ON s.id=rr.skill_id WHERE rr.role_id=? ORDER BY rr.importance DESC, s.name', (role['id'],))]
            roles.append(role)
        courses = []
        for row in db.execute('SELECT * FROM courses ORDER BY name'):
            course = dict(row)
            course['coverage'] = [dict(item) for item in db.execute('SELECT cs.skill_id, s.name AS skill_name, cs.coverage_level, cs.evidence FROM course_skills cs JOIN skills s ON s.id=cs.skill_id WHERE cs.course_id=? ORDER BY s.name', (course['id'],))]
            courses.append(course)
    return {'skills': skills, 'roles': roles, 'courses': courses}
