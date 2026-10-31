import sqlite3
import pandas as pd
import streamlit as st
import altair as alt

REMINDER_DAGE = 21

forbindelse = sqlite3.connect("traening.db")

st.title("Min træningstracker")
st.write("velkommen til min træningstracker! Her kan du logge dine træningssessioner og holde styr på dine fremskridt.")
st.write("Jeg er meget stolt over dette projekt, da det er mit første projekt, hvor jeg har brugt Python og Streamlit til at oprette en simpel webapplikation. Jeg håber, at du vil finde det nyttigt og inspirerende!")

# Hent programmet øverst, fordi flere faner bruger det (Program, Udvikling og Log PR)
ovelser = pd.read_sql_query("SELECT dag, navn, muskelgruppe, saet, rep_min, rep_max FROM ovelser", forbindelse)

# NY: hver øvelse kun én gang (Preacher curl og Calf raises står på to dage)
ovelsesnavne = ovelser["navn"].unique()

# Lav de fire faner
fane_program, fane_pr, fane_udvikling, fane_log = st.tabs(["Program", "PR", "Udvikling", "Log PR"])

# Fane 1: træningsprogrammet
with fane_program:
    st.subheader("træningsprogram 3 dage split")
    st.dataframe(
        ovelser,
        hide_index=True, # behøver ikke vise 0,1,2, altså tal på rækkerne
        column_config={
            "navn": "Øvelse",
            "saet": "Sæt",
            "rep_min": "Min. reps",
            "rep_max": "Maks. reps",
        },
    )

# Fane 2: nuværende PR og reminder
with fane_pr:
    #for at lave en 21 dages reminder skal vi kunne ændre vores dato som en tekststreng til at kunne arbejde med det matematisk
    #CAST konverter til specific datatype
    # vi anveder julianday('now') = dagens dato som tal, da vi  man kan ikke bare skrive '2026-10-25' - '2026-10-14'. Det er tekst, og tekst kan man ikke trække fra hinanden.

    st.subheader("Nuværende PR")
    # NY: GROUP BY navn, så samme øvelse på to dage giver én PR
    pr = pd.read_sql_query("""
    SELECT ovelser.navn, MAX(log.dato) AS seneste_test, log.kg, CAST(julianday('now') - julianday(MAX(log.dato)) AS INTEGER) AS dage_siden
    FROM log
    JOIN ovelser ON ovelser.id = log.ovelse_id
    GROUP BY ovelser.navn
    ;
    """, forbindelse)

    # Kun øvelser med kg
    styrke_pr = pr[pr["kg"].notna()]

    # NY: tom log = ingen kort, vis en besked i stedet
    if styrke_pr.empty:
        st.info("Ingen PR'er endnu. Log din første under fanen Log PR.")
    else:
        # Ét KPI-kort pr. øvelse, side om side
        kolonner = st.columns(len(styrke_pr))
        for kolonne, raekke in zip(kolonner, styrke_pr.itertuples()):
            with kolonne:
                st.metric(raekke.navn, f"{raekke.kg} kg")

        # Detaljer i tabel under kortene
        st.dataframe(
            pr,
            hide_index=True,
            column_config={
                "navn": "Øvelse",
                "seneste_test": "Seneste PR forsøg",
                "dage_siden": "Dage siden test",
                "kg": "Kg",
            },
        )

    skal_testes = pr[pr["dage_siden"] >= REMINDER_DAGE]

    st.subheader("Øvelser der venter på ny PR-test")

    if skal_testes.empty:
        st.success("Du er helt up to date med dine PR-tests")
    else:
        for raekke in skal_testes.itertuples():
            st.warning(f"{raekke.navn}: {raekke.dage_siden} dage siden sidste test")

# Fane 3: udvikling
with fane_udvikling:
    # Graf: vælg en øvelse og se udviklingen i kg over tid
    st.subheader("Udvikling over tid")
    valgt_graf_ovelse = st.selectbox("Vælg øvelse", ovelsesnavne)  # NY: ovelsesnavne

    # Hent alle tests for den valgte øvelse, ældste først
    historik = pd.read_sql_query("""
    SELECT log.dato, log.kg
    FROM log
    JOIN ovelser ON ovelser.id = log.ovelse_id
    WHERE ovelser.navn = ?
    ORDER BY log.dato
    """, forbindelse, params=(valgt_graf_ovelse,))

    # NY: ingen tests endnu = ingen graf
    if historik.empty:
        st.info("Ingen tests for denne øvelse endnu.")
    else:
        # Vælg tidsniveau for x-aksen
        tidsniveau = st.selectbox("Vis pr.", ["Dag", "Uge", "Måned", "År"])

        # Oversæt valget til Altairs eget ord for tidsniveauet
        tidsenheder = {
            "Dag": "yearmonthdate",
            "Uge": "yearweek",
            "Måned": "yearmonth",
            "År": "year",
        }

        # Vælg selv, hvor y-aksen skal starte
        y_start = st.number_input("Y-aksen starter ved (kg)", min_value=0.0, value=0.0, step=5.0)

        # Tegn bedste kg pr. periode med Altair
        graf = alt.Chart(historik).mark_line(point=True, clip=True).encode(
            x=alt.X("dato:T", timeUnit=tidsenheder[tidsniveau], title=tidsniveau),
            y=alt.Y("max(kg):Q", title="Kg", scale=alt.Scale(domainMin=y_start, zero=False)),
        )
        st.altair_chart(graf, width="stretch")  # NY: erstatter use_container_width

# Fane 4: log ny PR
with fane_log:
    st.subheader("log dine træningssessioner")

    with st.form("ny_pr"):
        valgt_ovelse = st.selectbox("Øvelse", ovelsesnavne)  # NY: ovelsesnavne
        dato = st.date_input("Dato")
        kg = st.number_input("Kg", min_value=0.0, step=2.5)
        reps = st.number_input("Reps", min_value=0, step=1)
        gem = st.form_submit_button("Gem PR")

    if gem:
        # NY: LIMIT 1, fordi samme navn kan stå på flere dage
        forbindelse.execute("""
        INSERT INTO log (ovelse_id, dato, kg, reps)
        VALUES ((SELECT id FROM ovelser WHERE navn = ? LIMIT 1), ?, ?, ?)
        """, (valgt_ovelse, str(dato), kg, reps))
        forbindelse.commit()
        st.rerun()