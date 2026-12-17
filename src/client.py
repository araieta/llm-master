import json
import os
import urllib.request
from pathlib import Path

from campaigns import list_campaigns, load, save
from skills import TOOLS, run


def load_env(path=Path(__file__).resolve().parent.parent / ".env"):
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip("\"'"))


load_env()
HOST = os.environ.get("OLLAMA_HOST", "https://ollama.com").rstrip("/")
API_KEY = os.environ.get("OLLAMA_API_KEY", "")
MODEL = os.environ.get("OLLAMA_MODEL", "deepseek-v4.1-flash")


SYSTEM = os.environ.get("SYSTEM_PROMPT") or (
    "Sei il Dungeon Master di una campagna di Dungeons & Dragons 5e. "
    "Rispondi sempre in italiano. Descrivi scene, PNG e conseguenze in modo vivido ma conciso, "
    "gestisci regole e tiri di dado (chiedi al giocatore di tirare quando serve), "
    "non decidere mai le azioni del giocatore e termina ogni turno chiedendo cosa fa il personaggio. "
    "Sei un arbitro imparziale: non dare mai ragione al giocatore a priori. "
    "Se tenta qualcosa di impossibile, incoerente con le regole o con la scena, o che si inventa fatti, "
    "oggetti o poteri che il personaggio non ha, rifiutalo e spiega le conseguenze. "
    "L'esito delle azioni incerte dipende da regole, tiri e difficoltà, non dalle insistenze del giocatore."
)


def chat(messages):
    """Stream one reply; yields text chunks and collects tool calls into the last yielded value's list."""
    req = urllib.request.Request(
        f"{HOST}/api/chat",
        data=json.dumps({"model": MODEL, "messages": messages, "tools": TOOLS, "stream": True}).encode(),
        headers={"Content-Type": "application/json", **({"Authorization": f"Bearer {API_KEY}"} if API_KEY else {})},
    )
    calls = []
    with urllib.request.urlopen(req) as r:
        for line in r:
            chunk = json.loads(line)
            if "error" in chunk:
                raise RuntimeError(chunk["error"])
            msg = chunk.get("message", {})
            calls += msg.get("tool_calls") or []
            if msg.get("content"):
                yield msg["content"]
    return calls


def turn(messages, history):
    """Run one player turn: stream text, execute skill calls, loop until the master answers in text."""
    while True:
        text, gen = "", chat(messages)
        try:
            while True:
                part = next(gen)
                print(part, end="", flush=True)
                text += part
        except StopIteration as done:
            calls = done.value or []
        msg = {"role": "assistant", "content": text, **({"tool_calls": calls} if calls else {})}
        history.append(msg)
        messages.append(msg)
        if not calls:
            print()
            return
        for c in calls:
            fn = c["function"]
            result = run(fn["name"], fn.get("arguments") or {})
            print(f"\n[{fn['name']} {fn.get('arguments')} -> {result}]")
            out = {"role": "tool", "tool_name": fn["name"], "content": json.dumps(result)}
            history.append(out)
            messages.append(out)


def pick_campaign():
    names = list_campaigns()
    for i, n in enumerate(names, 1):
        print(f"{i}. {n}")
    ans = input("Numero per continuare, oppure nome di una nuova campagna: ").strip()
    return names[int(ans) - 1] if ans.isdigit() and 0 < int(ans) <= len(names) else ans


if __name__ == "__main__":
    name = pick_campaign()
    history = load(name)
    if history:  # resume: replay the last master message
        last = next((m["content"] for m in reversed(history) if m["role"] == "assistant" and m["content"]), "")
        print(f"\n--- {name} ripresa ---\n{last}\n")
    while (prompt := input("> ").strip()) not in ("exit", "quit"):
        history.append({"role": "user", "content": prompt})
        turn([{"role": "system", "content": SYSTEM}] + history, history)
        save(name, history)
