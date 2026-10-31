
import sqlite3
import pandas as pd
import streamlit as st

REMINDER_DAGE = 21

st.title("Min træningstracker")
st.write("velkommen til min træningstracker! Her kan du logge dine træningssessioner og holde styr på dine fremskridt.")
st.write("Jeg er meget stolt over dette projekt, da det er mit første projekt, hvor jeg har brugt Python og Streamlit til at oprette en simpel webapplikation. Jeg håber, at du vil finde det nyttigt og inspirerende!")

st.subheader("træningsprogram 3 dage split")

forbindelse = sqlite3.connect("traening.db")

ovelser = pd.read_sql_query("SELECT dag, navn, muskelgruppe, saet, rep_min, rep_max FROM ovelser", forbindelse)

st.dataframe(ovelser, hide_index=True) # behøver ikke vise 0,1,2, altså tal på rækkerne 


#for at lave en 21 dages reminder skal vi kunne ændre vores dato som en tekststreng til at kunne arbejde med det matematisk
    #CAST konverter til specific datatype
    # vi anveder julianday('now') = dagens dato som tal, da vi  man kan ikke bare skrive '2026-10-25' - '2026-10-14'. Det er tekst, og tekst kan man ikke trække fra hinanden.

st.subheader("Nuværende PR")
pr = pd.read_sql_query("""
SELECT ovelser.navn, MAX(log.dato) AS seneste_test, log.kg, CAST(julianday('now') - julianday(MAX(log.dato)) AS INTEGER) AS dage_siden
FROM log
JOIN ovelser ON ovelser.id = log.ovelse_id
GROUP BY log.ovelse_id
;
""", forbindelse)
st.dataframe(pr, hide_index=True)

skal_testes = pr[pr["dage_siden"] >= REMINDER_DAGE]

st.subheader("Øvelser der venter på ny PR-test")

if skal_testes.empty:
    st.success("Du er helt up to date med dine PR-tests")
else:
    for raekke in skal_testes.itertuples():
     st.warning(f"{raekke.navn}: {raekke.dage_siden} dage siden sidste test")


st.subheader("log dine træningssessioner")

with st.form("ny_pr"):
    valgt_ovelse = st.selectbox("Øvelse", ovelser["navn"])
    dato = st.date_input("Dato")
    kg = st.number_input("Kg", min_value=0.0, step=2.5)
    reps = st.number_input("Reps", min_value=0, step=1)
    gem = st.form_submit_button("Gem PR")

if gem:
    forbindelse.execute("""
    INSERT INTO log (ovelse_id, dato, kg, reps)
    VALUES ((SELECT id FROM ovelser WHERE navn = ?), ?, ?, ?)
    """, (valgt_ovelse, str(dato), kg, reps))
    forbindelse.commit()
    st.rerun()


# Graf: vælg en øvelse og se udviklingen i kg over tid
st.subheader("Udvikling over tid")
valgt_graf_ovelse = st.selectbox("Vælg øvelse", ovelser["navn"])

# Hent alle tests for den valgte øvelse, ældste først
historik = pd.read_sql_query("""
SELECT log.dato, log.kg
FROM log
JOIN ovelser ON ovelser.id = log.ovelse_id
WHERE ovelser.navn = ?
ORDER BY log.dato
""", forbindelse, params=(valgt_graf_ovelse,))

# Tegn kg over tid
st.line_chart(historik, x="dato", y="kg")