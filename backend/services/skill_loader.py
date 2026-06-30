from pathlib import Path
import yaml
from typing import List, Dict, Any, Optional

SKILLS_DIR = Path(__file__).resolve().parent.parent.parent / "skills"


def _read_skill_file(path: Path) -> Optional[Dict[str, Any]]:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    except Exception:
        return None


def list_skills() -> List[Dict[str, Any]]:
    skills = []
    if not SKILLS_DIR.exists():
        return skills

    for file in SKILLS_DIR.glob("*.skill.yaml"):
        skill = _read_skill_file(file)
        if skill:
            skills.append(skill)
    return skills


def get_skill(skill_name: str) -> Optional[Dict[str, Any]]:
    for skill in list_skills():
        if skill.get("name") == skill_name:
            return skill
    return None
