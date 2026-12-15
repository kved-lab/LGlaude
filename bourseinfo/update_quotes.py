#!/usr/bin/env python3
"""Récupère les cotations (Stooq, CSV public) et écrit data.json.
Usage : python3 update_quotes.py /var/www/bourse/data.json
"""
import csv, io, json, os, sys, tempfile, urllib.request
from datetime import datetime, timezone

# (nom affiché, symbole Stooq, groupe)
SYMBOLS = [
    ("CAC 40", "^cac", "indices"),
    ("DAX 40", "^dax", "indices"),
    ("FTSE 100", "^ukx", "indices"),
    ("Dow Jones", "^dji", "indices"),
    ("S&P 500", "^spx", "indices"),
    ("Nasdaq", "^ndq", "indices"),
    ("Nikkei 225", "^nkx", "indices"),
    ("Brent ($/baril)", "cb.f", "matieres"),
    ("WTI ($/baril)", "cl.f", "matieres"),
]

def last_two_closes(symbol):
    url = f"https://stooq.com/q/d/l/?s={symbol}&i=d"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        rows = list(csv.DictReader(io.StringIO(r.read().decode("utf-8"))))
    rows = [x for x in rows if x.get("Close")]
    last, prev = rows[-1], rows[-2]
    return float(last["Close"]), float(prev["Close"]), last["Date"]

def main(out_path):
    data = {"updated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "indices": [], "matieres": []}
    for name, sym, group in SYMBOLS:
        try:
            close, prev, date = last_two_closes(sym)
            data[group].append({"name": name, "value": close,
                                "change": round((close - prev) / prev * 100, 2),
                                "date": date})
        except Exception as e:
            print(f"Échec {name} ({sym}) : {e}", file=sys.stderr)
    if not (data["indices"] or data["matieres"]):
        sys.exit("Aucune donnée récupérée, data.json conservé.")
    # écriture atomique
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(out_path) or ".")
    with os.fdopen(fd, "w") as f:
        json.dump(data, f, ensure_ascii=False)
    os.chmod(tmp, 0o644)
    os.replace(tmp, out_path)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data.json")
