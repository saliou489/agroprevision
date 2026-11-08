"""Page « Courbe NDVI » (EF-22) : parcelle et moyenne de sa culture, arrêtées à la date (jamais après la décade 7)."""

from datetime import date

import plotly.express as px
import streamlit as st

from agroprevision.interface import etat, libelles

st.set_page_config(page_title="AgroPrévision : courbe NDVI", layout="wide")
st.title("Courbe NDVI")
session = etat.session(st)
p = etat.perimetre(st, session)
colonnes = st.columns(3)
campagne = colonnes[0].selectbox("Campagne", p["campagnes"], index=len(p["campagnes"]) - 1)
if session.role == "producteur":
    parcelles = list(p["parcelles"])
else:
    cooperative = colonnes[1].selectbox("Coopérative", p["cooperatives"])
    liste = etat.client(st).get(f"/cooperatives/{cooperative}/parcelles", session)
    if not liste.ok:
        etat.erreur(st, liste, "liste")
    parcelles = sorted({x["parcelle_id"] for x in liste.donnees["parcelles"] if x["annee"] == campagne})
if not parcelles:
    st.info("Aucune parcelle pour cette campagne dans votre périmètre.")
    st.stop()
parcelle = colonnes[2].selectbox("Parcelle", parcelles)
jour = st.date_input("Date (la courbe s'arrête à cette date)", value=date(campagne, 10, 31),
                     min_value=date(campagne, 1, 1), max_value=date(campagne, 12, 31), format="DD/MM/YYYY")
r = etat.client(st).get(f"/parcelles/{parcelle}/ndvi", session, date=jour.isoformat())
if not r.ok:
    etat.erreur(st, r, "ndvi")
table = libelles.tableau_ndvi(r.donnees)
longue = table.melt(id_vars=libelles.COL_NDVI["decade"], var_name="Courbe", value_name="NDVI").dropna()
graphique = px.line(longue, x=libelles.COL_NDVI["decade"], y="NDVI", color="Courbe", line_dash="Courbe", symbol="Courbe",
                    markers=True, template="plotly_white", color_discrete_map=libelles.COULEURS_COURBES,
                    line_dash_map=libelles.TRAITS_COURBES, symbol_map=libelles.MARQUEURS_COURBES,
                    title=f"NDVI de la parcelle {parcelle} comparé à la moyenne de sa culture, campagne {campagne}",
                    labels={libelles.COL_NDVI["decade"]: "Décade de la campagne", "NDVI": "NDVI (indice de végétation)"})
graphique.update_layout(legend_title_text="Courbe", xaxis={"dtick": 1}, separators=", ")
st.plotly_chart(graphique, use_container_width=True, theme=None)
st.caption(libelles.legende_ndvi(r.donnees))
st.dataframe(libelles.tableau_ndvi_affiche(table), hide_index=True)
