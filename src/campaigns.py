import json
import re
from pathlib import Path

DIR = Path(__file__).resolve().parent.parent / "campaigns"


def _path(name: str) -> Path:
    slug = re.sub(r"[^\w-]+", "_", name.strip().lower()).strip("_")  # no path traversal
    if not slug:
        raise ValueError("nome campagna non valido")
    return DIR / f"{slug}.json"


def list_campaigns() -> list[str]:
    return sorted(json.loads(p.read_text(encoding="utf-8"))["name"] for p in DIR.glob("*.json"))


def load(name: str) -> list[dict]:
    """History without the system prompt; empty list for a new campaign."""
    p = _path(name)
    return json.loads(p.read_text(encoding="utf-8"))["history"] if p.exists() else []


def save(name: str, history: list[dict]) -> None:
    DIR.mkdir(exist_ok=True)
    p = _path(name)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps({"name": name, "history": history}, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(p)  # atomic: a crash mid-write never corrupts the save


if __name__ == "__main__":
    import tempfile

    DIR = Path(tempfile.mkdtemp())
    assert load("Mia Campagna") == []
    save("Mia Campagna", [{"role": "user", "content": "ciao è"}])
    assert load("mia campagna")[0]["content"] == "ciao è" and list_campaigns() == ["Mia Campagna"]
    assert _path("../../x").parent == DIR
    print("ok")
