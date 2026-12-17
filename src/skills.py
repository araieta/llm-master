import random
import re

_DICE = re.compile(r"^(\d*)d(\d+)([+-]\d+)?$")


def roll_dice(notation: str) -> dict:
    """Roll dice in standard notation, e.g. 'd20', '2d6+3'."""
    m = _DICE.match(notation.replace(" ", "").lower())
    if not m:
        return {"error": f"notazione non valida: {notation!r}"}
    n, sides, mod = int(m[1] or 1), int(m[2]), int(m[3] or 0)
    if not (1 <= n <= 100 and 2 <= sides <= 1000):
        return {"error": "numero o facce dei dadi fuori limite"}
    rolls = [random.randint(1, sides) for _ in range(n)]
    return {"notation": notation, "rolls": rolls, "modifier": mod, "total": sum(rolls) + mod}


def ability_check(modifier: int, dc: int, advantage: str = "none") -> dict:
    """d20 + modifier against a difficulty class. advantage: none | advantage | disadvantage."""
    rolls = [random.randint(1, 20) for _ in range(1 if advantage == "none" else 2)]
    die = max(rolls) if advantage == "advantage" else min(rolls)
    total = die + modifier
    return {
        "rolls": rolls, "used": die, "modifier": modifier, "total": total, "dc": dc,
        "success": total >= dc, "critical": "success" if die == 20 else "failure" if die == 1 else None,
    }


# Ollama tool schemas + dispatch table. Add a skill = write the function, add one entry here.
SKILLS = {"roll_dice": roll_dice, "ability_check": ability_check}
TOOLS = [
    {"type": "function", "function": {
        "name": "roll_dice",
        "description": "Tira dadi. Usalo per ogni tiro (danni, iniziativa, ecc.): non inventare mai i risultati.",
        "parameters": {"type": "object", "required": ["notation"], "properties": {
            "notation": {"type": "string", "description": "Es. 'd20', '2d6+3'"}}}}},
    {"type": "function", "function": {
        "name": "ability_check",
        "description": "Prova di caratteristica/abilità: d20 + modificatore contro una Classe Difficoltà.",
        "parameters": {"type": "object", "required": ["modifier", "dc"], "properties": {
            "modifier": {"type": "integer", "description": "Modificatore del personaggio"},
            "dc": {"type": "integer", "description": "Classe Difficoltà (5 facile, 10 media, 15 difficile, 20 molto difficile)"},
            "advantage": {"type": "string", "enum": ["none", "advantage", "disadvantage"]}}}}},
]


def run(name: str, args: dict) -> dict:
    fn = SKILLS.get(name)
    if not fn:
        return {"error": f"skill sconosciuta: {name}"}
    try:
        return fn(**args)
    except TypeError as e:
        return {"error": str(e)}


if __name__ == "__main__":
    assert roll_dice("2d6+3")["total"] in range(5, 16)
    assert "error" in roll_dice("abc")
    r = ability_check(0, 10, "disadvantage")
    assert r["used"] == min(r["rolls"]) and len(r["rolls"]) == 2
    assert "error" in run("nope", {})
    print("ok")
