import pandas as pd
import streamlit as st
import altair as alt
from sqlalchemy import text  # NY: bruges til at skrive (INSERT) til databasen

REMINDER_DAGE = 21

# NY: Forbindelse til PostgreSQL i Supabase (oplysninger hentes fra .streamlit/secrets.toml)
db = st.connection("postgresql", type="sql")

st.title("Min træningstracker")
st.write("velkommen til min træningstracker! Her kan du logge dine træningssessioner og holde styr på dine fremskridt.")
st.write("Jeg er meget stolt over dette projekt, da det er mit første projekt, hvor jeg har brugt Python og Streamlit til at oprette en simpel webapplikation. Jeg håber, at du vil finde det nyttigt og inspirerende!")

# Hent programmet øverst, fordi flere faner bruger det (Program, Udvikling og Log PR)
ovelser = db.query("SELECT dag, navn, muskelgruppe, saet, rep_min, rep_max FROM ovelser ORDER BY id", ttl=0)

# hver øvelse kun én gang (Preacher curl og Calf raises står på to dage)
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
    # NY: i PostgreSQL er dato en rigtig DATE, så CURRENT_DATE - dato giver direkte antal dage

    st.subheader("Nuværende PR")
    # NY: DISTINCT ON = behold kun nyeste række pr. øvelse (erstatter SQLites MAX-trick)
    pr = db.query("""
    SELECT DISTINCT ON (ovelser.navn)
           ovelser.navn,
           log.dato AS seneste_test,
           log.kg,
           CURRENT_DATE - log.dato AS dage_siden
    FROM log
    JOIN ovelser ON ovelser.id = log.ovelse_id
    ORDER BY ovelser.navn, log.dato DESC
    """, ttl=0)

    # Kun øvelser med kg
    styrke_pr = pr[pr["kg"].notna()]

    # tom log = ingen kort, vis en besked i stedet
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
    valgt_graf_ovelse = st.selectbox("Vælg øvelse", ovelsesnavne)

    # Hent alle tests for den valgte øvelse, ældste først
    # NY: :navn i stedet for ?, og params som dictionary
    historik = db.query("""
    SELECT log.dato, log.kg
    FROM log
    JOIN ovelser ON ovelser.id = log.ovelse_id
    WHERE ovelser.navn = :navn
    ORDER BY log.dato
    """, params={"navn": valgt_graf_ovelse}, ttl=0)

    # ingen tests endnu = ingen graf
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
        st.altair_chart(graf, width="stretch")

# Fane 4: log ny PR
with fane_log:
    st.subheader("log dine træningssessioner")

    with st.form("ny_pr"):
        valgt_ovelse = st.selectbox("Øvelse", ovelsesnavne)
        dato = st.date_input("Dato")
        kg = st.number_input("Kg", min_value=0.0, step=2.5)
        reps = st.number_input("Reps", min_value=0, step=1)
        gem = st.form_submit_button("Gem PR")

    if gem:
        # NY: åbn en session, udfør INSERT med navngivne pladsholdere, og commit
        with db.session as session:
            session.execute(text("""
            INSERT INTO log (ovelse_id, dato, kg, reps)
            VALUES ((SELECT id FROM ovelser WHERE navn = :navn LIMIT 1), :dato, :kg, :reps)
            """), {"navn": valgt_ovelse, "dato": dato, "kg": kg, "reps": reps})
            session.commit()
        st.rerun()