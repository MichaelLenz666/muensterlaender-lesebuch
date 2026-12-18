"""Wandelt die Wochendateien wNN.md (Hauptartikel 22.2.–23.12.2027) in Blatt-JSONs um.
Aufruf: python3 Werkzeuge/jahrestexte.py WOCHENORDNER
Schreibt content/61.json … content/365.json und hängt die Einträge an content/index.json an."""
import json, re, sys, glob, datetime
from pathlib import Path
root = Path(__file__).resolve().parent.parent
content = root / "Quellcode/app/src/main/assets/content"
src = Path(sys.argv[1])
index = [x for x in json.loads((content / "index.json").read_text(encoding="utf-8")) if x["id"] <= 60]
PLACES = sorted(set(p for x in index for p in x.get("places", [])) | set(
    "Gronau Nordhorn Bentheim Bocholt Borken Enschede Metelen Heek Nienborg Legden Asbeck Lingen Hopsten Eggerode "
    "Billerbeck Steinfurt Burgsteinfurt Borghorst Schüttorf Neuenhaus Uelsen Emlichheim Velen Ramsdorf Anholt Gemen "
    "Elten Suderwick Nordkirchen Ibbenbüren Gildehaus Losser Coevorden Bevergern Saerbeck Laer Altenberge Haltern "
    "Dorsten Isselburg Rhede Gescher Reken Raesfeld Havixbeck Senden Ascheberg Drensteinfurt Ahlen Beckum Everswinkel".split()))
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
entries = []
for f in sorted(src.glob("w[0-9][0-9].md")):
    text = f.read_text(encoding="utf-8")
    theme = text.split("\n", 1)[0].split("·", 1)[-1].strip()
    for part in re.split(r"(?m)^(?=### )", text)[1:]:
        lines = part.strip().split("\n")
        m = re.match(r"### \w\w (\d+)\.(\d+)\. · (.+)", lines[0])
        day, month, title = int(m[1]), int(m[2]), m[3].strip()
        blocks, sources, para = [], [], []
        def flush():
            if para: blocks.append({"type": "paragraph", "text": " ".join(para).strip()}); para.clear()
        for line in lines[1:]:
            s = line.strip()
            if not s: flush(); continue
            if s.startswith("#### "): flush(); blocks.append({"type": "heading", "text": s[5:].strip()}); continue
            if re.match(r"^\*Quellen?:", s):
                flush(); body = re.sub(r"^\*Quellen?:\s*", "", s).rstrip("*").strip()
                for item in re.split(r"\s+·\s+|;\s+", body):
                    item = item.strip(" ;·")
                    if not item: continue
                    lm = LINK.search(item)
                    label = LINK.sub(lambda k: k[1], item).strip()
                    sources.append({"label": label, "url": lm[2]} if lm else {"label": label})
                continue
            para.append(s)
        flush()
        entries.append({"date": datetime.date(2027, month, day), "title": title, "theme": theme, "blocks": blocks, "sources": sources})
entries.sort(key=lambda e: e["date"])
assert entries[0]["date"] == datetime.date(2027, 2, 22) and len(entries) == 305, (entries[0]["date"], len(entries))
for old in content.glob("*.json"):
    if re.fullmatch(r"\d+", old.stem) and int(old.stem) > 60: old.unlink()
for n, e in enumerate(entries, start=61):
    first = " ".join([e["title"]] + [b["text"] for b in e["blocks"][:2]])
    places = [p for p in PLACES if re.search(r"(?<![\wäöü])" + re.escape(p) + r"(?:er|s)?(?![\wäöü])", first)]
    data = {"id": n, "date": e["date"].isoformat(), "title": e["title"], "context": e["theme"],
            "blocks": e["blocks"], "further": [], "sources": e["sources"], "related": []}
    (content / f"{n:02d}.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    index.append({"id": n, "date": data["date"], "title": e["title"], "context": e["theme"], "places": places})
(content / "index.json").write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(len(index), "Einträge im Index, letzter:", index[-1]["date"])
