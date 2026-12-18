#!/usr/bin/env python3
"""Prüft die Daten des Plattformkonzepts auf Verweise und erzeugt die
Wertschöpfungsmatrix (Komponente x Stufe) als CSV für die Applikation.

Aufruf:  python3 werkzeuge/pruefe_daten.py [--matrix ausgabe.csv]
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

DATEN = Path(__file__).resolve().parent.parent / "daten"


def lade(name):
    with open(DATEN / name, encoding="utf-8") as f:
        return json.load(f)


def main():
    stufen = {s["id"] for s in lade("01_wertschoepfungsstufen.json")["stufen"]}
    hebel_d = lade("02_hebel.json")
    hebel = {h["id"] for h in hebel_d["hebel"]}
    kpi = {k["id"] for k in lade("03_kpi.json")["kpi"]}
    plattform = lade("04_plattform.json")
    rollen = {r["id"] for r in plattform["rollen"]}
    laender = {l["id"] for l in plattform["laenderpakete"]}
    lstufen = {s["id"] for s in plattform["leistungsstufen"]["stufen"]}
    umfaenge = {u["id"] for u in plattform["leistungsumfang"]}
    rolle_umfang = {r["id"]: r["umfang"] for r in plattform["rollen"]}
    brennstoffe = {b["id"]: b for b in plattform["brennstoffpakete"]["pakete"]}
    komp_d = lade("05_komponenten.json")
    gruppen = {g["id"] for g in komp_d["gruppen"]}
    komponenten = {k["id"]: k for k in komp_d["komponenten"]}
    module = {m["id"] for m in lade("06_module.json")["module"]}
    fragen_d = lade("07_fragen.json")
    fragen = {f["id"]: f for f in fragen_d["fragen"]}
    arten = set(fragen_d["messgroessen_arten"])
    mw = lade("08_projekte_messwerte.json")
    projekte = {p["id"] for p in mw["projekte"]}
    szenarien = {s["id"] for s in mw["szenarien"]}
    rest = lade("10_projekt_risiken_unterlagen.json")

    fehler = []

    def pruefe(bed, text):
        if not bed:
            fehler.append(text)

    for h in hebel_d["hebel"]:
        for k in h["kpi"]:
            pruefe(k in kpi, f"Hebel {h['id']}: KPI {k} unbekannt")
    for k in komponenten.values():
        pruefe(k["gruppe"] in gruppen, f"{k['id']}: Gruppe {k['gruppe']} unbekannt")
        pruefe(k["rolle"] in rollen, f"{k['id']}: Rolle {k['rolle']} unbekannt")
        pruefe(k["modul"] is None or k["modul"] in module, f"{k['id']}: Modul {k['modul']} unbekannt")
        pruefe(k.get("umfang") in umfaenge, f"{k['id']}: Leistungsumfang {k.get('umfang')} unbekannt")
        pruefe(rolle_umfang.get(k["rolle"]) == k.get("umfang"), f"{k['id']}: Umfang passt nicht zur Rolle {k['rolle']}")
        for b in k.get("brennstoffe", []):
            pruefe(b in brennstoffe, f"{k['id']}: Brennstoff {b} unbekannt")
        for schluessel in k["soll"]:
            pruefe(schluessel.split("_")[0] in stufen, f"{k['id']}: Stufe in '{schluessel}' unbekannt")
    for b in brennstoffe.values():
        for k in b["moegliche_foerdertechnik"]:
            pruefe(k in komponenten, f"Brennstoffpaket {b['id']}: Komponente {k} unbekannt")
    for f in fragen.values():
        pruefe(f["komponente"] is None or f["komponente"] in komponenten, f"{f['id']}: Komponente {f['komponente']} unbekannt")
        pruefe(f["stufe"] in stufen, f"{f['id']}: Stufe {f['stufe']} unbekannt")
        for h in f["hebel"]:
            pruefe(h in hebel, f"{f['id']}: Hebel {h} unbekannt")
        for k in f["kpi"]:
            pruefe(k in kpi, f"{f['id']}: KPI {k} unbekannt")
        for m in f["messgroessen"]:
            pruefe(m["art"] in arten, f"{f['id']}: Messgrössenart {m['art']} unbekannt")
    for p in mw["projekte"]:
        pruefe(p["leistungsstufe"] is None or p["leistungsstufe"] in lstufen, f"{p['id']}: Leistungsstufe unbekannt")
        pruefe(p["land"] is None or p["land"] in laender, f"{p['id']}: Land unbekannt")
        pruefe(p.get("brennstoff") is None or p["brennstoff"] in brennstoffe, f"{p['id']}: Brennstoff unbekannt")
        for k in p.get("foerdertechnik", []):
            pruefe(k in komponenten, f"{p['id']}: Fördertechnik {k} unbekannt")
    for i, z in enumerate(mw["messwerte"]):
        ort = f"Messwert {i + 1}"
        pruefe(z["projekt"] in projekte, f"{ort}: Projekt {z['projekt']} unbekannt")
        pruefe(z["szenario"] in szenarien, f"{ort}: Szenario {z['szenario']} unbekannt")
        pruefe(z["frage"] in fragen, f"{ort}: Frage {z['frage']} unbekannt")
        if z["frage"] in fragen:
            ids = {m["id"] for m in fragen[z["frage"]]["messgroessen"]}
            pruefe(z["messgroesse"] in ids, f"{ort}: Messgrösse {z['messgroesse']} gehört nicht zu {z['frage']}")
        pruefe(z["status"] in mw["status_werte"], f"{ort}: Status {z['status']} unbekannt")
        pruefe(z.get("stufe") is None or z["stufe"] in stufen, f"{ort}: Stufe unbekannt")
    for r in rest["risiken"]:
        for fr in r["betrifft"].get("fragen", []):
            pruefe(fr in fragen, f"Risiko {r['id']}: Frage {fr} unbekannt")
    for u in rest["besichtigung"]["unterlagen"]:
        for fr in u.get("fuer_fragen", []):
            pruefe(fr in fragen, f"Unterlage {u['id']}: Frage {fr} unbekannt")

    print(f"Komponenten: {len(komponenten)}  Fragen: {len(fragen)} (★ {sum(f['stern'] for f in fragen.values())})  Messwerte: {len(mw['messwerte'])}")
    print("Komponenten je Plattformrolle:", dict(Counter(k["rolle"] for k in komponenten.values())))
    print("Komponenten je Leistungsumfang:", dict(Counter(k["umfang"] for k in komponenten.values())))
    print("Komponenten je Modul:", dict(Counter(k["modul"] or "ohne" for k in komponenten.values())))
    print("Fragen je Ist-Stufe:", dict(sorted(Counter(f["stufe"] for f in fragen.values()).items())))

    if "--matrix" in sys.argv:
        ziel = Path(sys.argv[sys.argv.index("--matrix") + 1])
        with open(ziel, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["komponente", "name", "gruppe", "modul", "umfang", "rolle", "stufe", "art", "taetigkeit"])
            for k in komponenten.values():
                for schluessel, text in k["soll"].items():
                    if text:
                        stufe, art = schluessel.split("_", 1)
                        w.writerow([k["id"], k["name"], k["gruppe"], k["modul"] or "", k["umfang"], k["rolle"], stufe, art, text])
        print(f"Matrix geschrieben: {ziel}")

    if fehler:
        print(f"\n{len(fehler)} Fehler:")
        for t in fehler:
            print("  -", t)
        sys.exit(1)
    print("Alle Verweise gültig.")


if __name__ == "__main__":
    main()
