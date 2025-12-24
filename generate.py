"""Gera a pixel art do calendário em um repositório Git vazio.

As datas são retroativas por design e não representam trabalho nesses dias.
"""
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import os
import subprocess

START = date(2025, 12, 24)
END = date(2026, 12, 23)
ROOT = Path(__file__).resolve().parent

W,H=53,7
p=[[1]*W for _ in range(H)]
def put(x,y,v):
 if 0<=x<W and 0<=y<H:p[y][x]=max(p[y][x],v)
def line(points,v):
 for x,y in points:put(x,y,v)
# Planeta com anéis à esquerda.
line([(5,2),(6,1),(7,1),(8,1),(9,2),(10,3),(9,4),(8,5),(7,5),(6,5),(5,4),(4,3)],4)
for y in (2,3,4):
 for x in range(6,9):put(x,y,3)
line([(2,4),(3,4),(4,4),(5,4),(6,4),(7,4),(8,3),(9,3),(10,3),(11,3),(12,2)],2)
line([(3,5),(4,5),(5,5),(6,5),(7,5),(8,5),(9,4),(10,4),(11,4)],2)
# Rastro curvo entre planeta e nave.
for x,y in [(14,3),(15,3),(16,3),(17,4),(18,3),(19,3),(20,3),(21,4),(22,4),(23,3),(24,3),(25,3),(26,2),(27,3),(28,3),(29,3),(30,3),(31,3),(32,3)]:put(x,y,3)
for x,y in [(16,4),(19,4),(22,3),(25,2),(27,2),(30,2)]:put(x,y,2)
# Nave apontando para a direita.
line([(35,2),(36,1),(37,1),(38,2),(39,2),(40,2),(41,2),(42,2),(43,2),(44,3),(45,3),(46,3),(47,3),(44,4),(43,4),(42,4),(41,4),(40,4),(39,4),(38,4),(37,5),(36,5),(35,4)],4)
for x in range(35,44):put(x,3,4)
for x in range(39,43):put(x,3,2)
line([(34,2),(33,2),(34,4),(33,4),(34,3)],3)
line([(36,0),(37,0),(38,0),(36,6),(37,6)],3)
# Estrelas, brilhos e pequenos detalhes.
for x,y in [(2,1),(15,0),(20,1),(25,5),(29,0),(31,6),(49,1),(50,5),(13,6),(52,3)]:
 put(x,y,4)
 for dx,dy in [(-1,0),(1,0),(0,-1),(0,1)]:put(x+dx,y+dy,2)
for x,y in [(18,6),(22,0),(28,5),(49,6),(1,6),(51,0)]:put(x,y,2)

def commit(message: str, day: date) -> None:
    timestamp = datetime.combine(day, datetime.min.time(), timezone.utc).replace(hour=12)
    env = os.environ.copy()
    env["GIT_AUTHOR_DATE"] = timestamp.isoformat()
    env["GIT_COMMITTER_DATE"] = timestamp.isoformat()
    subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
    subprocess.run(["git", "commit", "-q", "-m", message], cwd=ROOT, env=env, check=True)


def draw() -> str:
    symbols = {1: ".", 2: "+", 3: "O", 4: "#"}
    return "\n".join("".join(symbols[level] for level in row) for row in p)


if __name__ == "__main__":
    if subprocess.run(["git", "rev-list", "--count", "HEAD"], cwd=ROOT, capture_output=True).returncode == 0:
        raise SystemExit("Gere a arte apenas em um repositório vazio.")
    (ROOT / "preview.txt").write_text(draw() + "\n", encoding="utf-8")
    commit("art: iniciar cena espacial gerada em 2026-12-23", START)
    pixels = ROOT / "pixels"
    pixels.mkdir(exist_ok=True)
    calendar_start = START - timedelta(days=(START.weekday() + 1) % 7)
    day = START
    while day <= END:
        delta = (day - calendar_start).days
        level = p[delta % 7][delta // 7]
        path = pixels / f"{day.isoformat()}.md"
        path.write_text(
            f"# Célula {day.isoformat()}\n\n"
            "Pixel de arte gerado em 2026-12-23 com data retroativa.\n"
            "Não representa uma contribuição real nesta data.\n",
            encoding="utf-8",
        )
        commit(f"art: pintar célula {day.isoformat()} (camada 1/{level})", day)
        for layer in range(2, level + 1):
            with path.open("a", encoding="utf-8") as handle:
                handle.write(f"Camada visual {layer}/{level}.\n")
            commit(f"art: reforçar célula {day.isoformat()} (camada {layer}/{level})", day)
        day += timedelta(days=1)
