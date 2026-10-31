# Træningstracker

Projektet startede som et personligt behov: jeg ville have en nemmere måde at følge min egen træning på end noter i hånden eller rodede lister i Notes-appen. Undervejs voksede det til et læringsprojekt, hvor jeg byggede hele appen fra bunden for at få praktisk erfaring med datamodellering, SQL og Python.

Formålet er at sikre progression og give et overskueligt overblik over, hvordan den reelle udvikling har været over tid..

## Funktioner
- Viser mit træningsprogram (3-dages split) med sæt og rep-interval
- Logger en ny PR (øvelse, dato, kg og reps) direkte fra appen
- Viser nuværende PR for hver øvelse
- Minder mig om at teste en øvelse igen, når der er gået 21 dage
- Graf over udviklingen i kg for hver øvelse

## Teknologier
- **Python 3.14**
- **Streamlit** - web-interface
- **SQLite** - database
- **pandas** - databehandling
- **Git/GitHub** - versionsstyring

## Datamodel
To tabeller, koblet med en fremmednøgle:

**ovelser** (programmet)
`id, navn, dag, muskelgruppe, saet, rep_min, rep_max, type`

**log** (PR-historik)
`id, ovelse_id → ovelser.id, dato, kg, reps, minutter`

Nuværende PR og dage siden sidste test gemmes ikke, men beregnes med SQL (`JOIN`, `GROUP BY`, `MAX`, `julianday`).

## Kør projektet lokalt
```
git clone https://github.com/ahmadsemhan-droid/traeningstracker.git
cd traeningstracker
python -m venv .venv
```
Aktivér miljøet:
- Windows: `.venv\Scripts\activate`
- Mac: `source .venv/bin/activate`

```
pip install -r requirements.txt
python database.py
python program.py
streamlit run app.py
```

## Hvad jeg har lært
- At designe en datamodel med primær- og fremmednøgler
- SQL: `CREATE TABLE`, `INSERT`, `SELECT`, `JOIN`, `GROUP BY`
- Parameteriserede forespørgsler (`?`) for at undgå SQL injection
- At bygge en web-app med Streamlit og pandas
- Git-workflow på tværs af to computere (Mac og Windows)