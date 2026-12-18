# Plattformkonzept Biomasse-Heizzentrale: Datenmodell für die Wertschöpfungs-Applikation

Quelle: «Biomasse-Anlage: Business Case Struktur und Fragen zur Besichtigung» (16.12.2026, Tom), inklusive Komponentenanalyse und Anlagenübersicht Schmid.

Die Daten sind so gegliedert, dass eine Applikation die Wertschöpfung **je Komponente, Stufe und Plattformparameter** zeigen kann. Dazu gehört vor allem, wie viel Arbeit von der Baustelle (Stufen 5 und 6) ins Werk Polen (Stufen 3 und 4) wandert und was das für Projekt-EBIT und KPI bedeutet.

## Leitidee der Gliederung

Jede Information hängt an **einer Komponente** und **einer Wertschöpfungsstufe**. Daraus ergeben sich drei Achsen, nach denen die Applikation filtern und aggregieren kann:

| Achse | Werte | Datei |
| --- | --- | --- |
| Wo entsteht die Arbeit? | Stufen S1–S7 (Planung, Werk, Baustelle, Service) | `01_wertschoepfungsstufen.json` |
| Was wird gebaut? | Gruppen A–F → 28 Komponenten → Module M1–M6 | `05_komponenten.json`, `06_module.json` |
| Wie weit ist es standardisiert? | Plattformrolle KERN / STUFE / LAND / INDIVIDUELL, Leistungsstufe, Länderpaket | `04_plattform.json` |

Die **Fragen** der Besichtigung sind Messpunkte, die diese Achsen mit Ist-Werten füllen. Über **Hebel** und **KPI** wirkt das Ergebnis aufs Projekt-EBIT.

## Datenmodell

```mermaid
erDiagram
    STUFE ||--o{ KOMPONENTE_SOLL : "Zieltätigkeit je Stufe"
    GRUPPE ||--o{ KOMPONENTE : enthaelt
    MODUL ||--o{ KOMPONENTE : "geliefert in"
    PLATTFORMROLLE ||--o{ KOMPONENTE : klassiert
    KOMPONENTE ||--o{ KOMPONENTE_SOLL : hat
    KOMPONENTE ||--o{ FRAGE : "wird gemessen durch"
    STUFE ||--o{ FRAGE : "Ist-Stufe"
    FRAGE ||--|{ MESSGROESSE : liefert
    FRAGE }o--o{ HEBEL : wirkt_auf
    FRAGE }o--o{ KPI : "Baseline für"
    HEBEL ||--|{ KPI : "gemessen mit"
    KPI }o--|| EBIT : treibt
    PROJEKT ||--o{ MESSWERT : hat
    FRAGE ||--o{ MESSWERT : beantwortet
    LEISTUNGSSTUFE ||--o{ PROJEKT : einordnung
    LAENDERPAKET ||--o{ PROJEKT : einordnung
    MESSWERT }o--|| SZENARIO : "IST oder ZIEL"
```

## Dateien

| Datei | Inhalt | Schlüssel |
| --- | --- | --- |
| `daten/01_wertschoepfungsstufen.json` | 7 Stufen mit Ort (DACH, Werk Polen, Baustelle) und Ziel (aufnehmen, entlasten …) | `S1`–`S7` |
| `daten/02_hebel.json` | 4 Hebel, Ergebnisziel EBIT, Controlling-Parameter (Projekte/Jahr, Auftragswert, DB, Ramp-up, Stundensätze) | `H1`–`H4`, `P_*` |
| `daten/03_kpi.json` | 5 KPI mit Formel, Richtung und Baseline-Blöcken | `K1`–`K5` |
| `daten/04_plattform.json` | Plattformrollen, Leistungsstufen, Länderpakete mit Emissionsgrenzwerten, EU-Regulatorik | `KERN` …, `LS4`–`LS7`, `DE`/`CH`/`AT` |
| `daten/05_komponenten.json` | 6 Gruppen, 28 Komponenten mit Modul, Plattformrolle und Soll-Tätigkeit je Stufe (Eigenfertigung, Einkauf, Werk, Baustelle) | `A1` … `F4` |
| `daten/06_module.json` | Module M1–M6 mit Werksprüfung und Restarbeit; Masse/Gewichte noch offen | `M1`–`M6` |
| `daten/07_fragen.json` | 39 Fragen (18 ★) mit Messgrössen, Einheit, Ist-Stufe, Hebel, KPI, Trennung eigen/Sub | `A_01` … `QO_04` |
| `daten/08_projekte_messwerte.json` | Projekte P01 (Referenz) bis P04, Szenarien IST/ZIEL, **leere Faktentabelle** `messwerte` mit Zeilenvorlage | `P01` … |
| `daten/09_referenz_schmid.json` | Baureihen und Typentabellen (UTSR, UTSK/UTSP, UTSD, Stückholz) zur Prüfung Leistungsstufe und Einbringmasse | — |
| `daten/10_projekt_risiken_unterlagen.json` | 4 Projektphasen mit Gates, 4 Risiken mit Bezug auf Fragen/Module, Besichtigungsroute, Unterlagen-Checkliste | `PH*`, `R*`, `U*` |
| `daten/11_wertschoepfungsmatrix_soll.csv` | Generiert: flache Tabelle Komponente × Stufe × Tätigkeit (Soll) | — |
| `werkzeuge/pruefe_daten.py` | Prüft alle Verweise und erzeugt die Matrix-CSV | — |

## Messwerte erfassen

Eine Zeile in `messwerte` ist ein Wert:

```json
{ "projekt": "P01", "szenario": "IST", "frage": "A_01", "messgroesse": "stunden",
  "personal": "eigen", "stufe": "S5", "wert": 120, "einheit": "h",
  "status": "geschaetzt", "quelle": "Nachkalkulation", "bemerkung": null }
```

- `status`: `gemessen`, `geschaetzt` oder `offen` (Vorgabe aus dem Dokument).
- `personal`: `eigen` oder `sub` bei Stunden, sonst `null`.
- `stufe`: wo die Arbeit tatsächlich anfiel. So lässt sich im Szenario `ZIEL` dieselbe Arbeit auf S3/S4 buchen und die Verschiebung zeigen.

Nach jeder Erfassung prüfen:

```bash
python3 plattformkonzept/werkzeuge/pruefe_daten.py --matrix plattformkonzept/daten/11_wertschoepfungsmatrix_soll.csv
```

## Ansichten, die die Daten tragen

| Ansicht | Daten | Parameter (Filter) |
| --- | --- | --- |
| **Wertschöpfungs-Matrix**: Komponenten (Zeilen) × Stufen S1–S7 (Spalten), Zelle = Tätigkeit bzw. Stunden | `05`, `08` | Plattformrolle, Modul, Gruppe, Szenario |
| **Verlagerung Baustelle → Werk**: Stunden S5/S6 im IST gegen S3/S4 im ZIEL, als Balken oder Sankey | `08`, `05` | Projekt, Leistungsstufe, eigen/Sub |
| **Plattform-Landkarte**: Anteil Komponenten bzw. Stunden je Rolle KERN/STUFE/LAND/INDIVIDUELL | `04`, `05`, `08` | Leistungsstufe, Land |
| **Werttreiberbaum**: EBIT ← KPI ← Hebel ← Fragen, mit Füllstand (wie viele Fragen gemessen/geschätzt/offen) | `02`, `03`, `07`, `08` | Projekt, ★ |
| **KPI-Cockpit**: K1–K5 Baseline gegen Ziel, je Projekt | `03`, `08` | Projekt, Szenario |
| **Modul-Check**: Modulmasse gegen Einbringöffnung (F_01) und Schmid-Referenzmasse | `06`, `07`, `09` | Leistungsstufe |
| **Länderpakete**: Grenzwerte DE/CH/AT, gemessene Emissionen (QN_02) | `04`, `08` | Land |
| **Erhebungsstand**: Fortschritt der Besichtigung je Block, ★-Fragen zuerst, Unterlagen-Checkliste | `07`, `08`, `10` | Projekt, Block |

KPI-Berechnung für die Applikation (siehe `03_kpi.json`):

- **K1 Vorfertigungsgrad** = Stunden auf S3+S4 ÷ Stunden auf S3–S6
- **K2 Baustellenstunden** = Stunden auf S5+S6 ÷ `leistung_mw` des Projekts
- **K3 Durchlaufzeit** = `datum_abnahme` − `datum_design_freeze` (Projekt)
- **K4 Änderungs-/Nacharbeitskosten** = Summe Messgrössen der Art `kosten` und `nacharbeit_stunden` × Stundensatz ÷ `auftragswert`
- **K5 Serviceanteil** = Projekte mit `wartungsvertrag = true` ÷ alle Projekte

## Annahmen in dieser Gliederung

Diese Punkte stehen nicht ausdrücklich im Quelldokument und sind in den Daten mit `quelle: "annahme"` bzw. `rolle_quelle: "annahme"` markiert:

1. **Namen der 7 Stufen und der 4 Hebel.** Die beiden Diagramme liegen nur als Titel vor. Stufen und Hebel sind aus Komponentenanalyse, Einleitung und KPI-Tabelle rekonstruiert und sollten mit dem Original-Diagramm abgeglichen werden.
2. **Plattformrolle je Komponente.** Das Dokument legt nur Kern (Kessel, Hydraulik, Schaltschrank, Steuerung) und Individuell (Gebäude, Silo, Netzanschluss, Kamin) fest. Feuerung, Förderer, Abgas sind als Leistungsstufe, Elektrofilter und SNCR als Länderpaket eingeordnet.
3. **Leistungsstufen** sind aus den UTSR-Baugrössen abgeleitet (Typen mit gleichen Abmessungen = eine Stufe). Die Referenzanlage liegt in LS6 (2000/2400 kW).
4. **Ergänzte Komponenten**: Rauchgaskanäle (D4), Kabel (E5), Software (E6), Durchbrüche (F3) und Netzanschluss (F4) kommen nur in den Fragen bzw. im Text vor und wurden als eigene Komponenten angelegt, damit jede Frage an einer Komponente hängt.
5. **Schmid-Werte** wurden laut Quelldokument automatisch ausgelesen und sind vor Verwendung am Original zu prüfen.
