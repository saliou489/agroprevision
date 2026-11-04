"""Page « Parcelles » (EF-21) : rendement prévu et intervalle probable de chaque parcelle, tels que l'API les renvoie."""

from datetime import date

import streamlit as st

from agroprevision.interface import etat, libelles

st.set_page_config(page_title="AgroPrévision : parcelles", layout="wide")
st.title("Parcelles : rendement prévu")
session = etat.session(st)
if session.role == "producteur":
    st.info("Le rôle producteur n'a pas accès aux listes de parcelles d'une coopérative. "
            "Posez votre question sur vos parcelles dans la page « Assistant ».")
    st.stop()
p = etat.perimetre(st, session)
if not p["cooperatives"]:
    st.info("Aucune coopérative dans votre périmètre.")
    st.stop()

colonnes = st.columns(4)
cooperative = colonnes[0].selectbox("Coopérative", p["cooperatives"])
campagne = colonnes[1].selectbox("Campagne", p["campagnes"], index=len(p["campagnes"]) - 1)
jour = colonnes[2].date_input("Date de la prévision", value=date(campagne, 10, 31), min_value=date(campagne, 1, 1),
                              max_value=date(campagne, 12, 31), format="DD/MM/YYYY")
r = etat.client(st).get(f"/cooperatives/{cooperative}/previsions", session, date=jour.isoformat())
if not r.ok:
    etat.erreur(st, r, "parcelles")
choix_culture = colonnes[3].selectbox("Culture", [libelles.LIBELLE_TOUTES, *libelles.cultures(r.donnees)])
table = libelles.tableau_parcelles(r.donnees, None if choix_culture == libelles.LIBELLE_TOUTES else choix_culture)
TRIS = {"Rendement prévu, du plus haut au plus bas": (libelles.COL_PARCELLES["q50"], False),
        "Rendement prévu, du plus bas au plus haut": (libelles.COL_PARCELLES["q50"], True),
        "Parcelle": (libelles.COL_PARCELLES["parcelle_id"], True)}
tri = st.selectbox("Trier par", list(TRIS))
colonne, croissant = TRIS[tri]
table = table.sort_values(colonne, ascending=croissant, na_position="last")
if table.empty:
    st.info("Aucune parcelle pour ces filtres.")
else:
    st.dataframe(table, hide_index=True, use_container_width=True, column_config={
        libelles.COL_PARCELLES["q50"]: st.column_config.NumberColumn(format="%.2f"),
        libelles.COL_PARCELLES["surface_ha"]: st.column_config.NumberColumn(format="%.2f")})
    sans = int(table[libelles.COL_PARCELLES["raison"]].astype(bool).sum())
    st.caption(f"{len(table)} parcelle(s), dont {sans} sans prévision possible à cette date (raison en remarque). "
               f"Intervalle probable : {r.donnees['intervalle']}. Modèle : version {r.donnees['version_modele']}.")
