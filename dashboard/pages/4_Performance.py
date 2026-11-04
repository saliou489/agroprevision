"""Page « Performance » (EF-23, D-90) : métriques des protocoles S, D, R et ST, avec leur source ; jamais T."""

import streamlit as st

from agroprevision.interface import etat, libelles

st.set_page_config(page_title="AgroPrévision : performance", layout="wide")
st.title("Performance des modèles")
session = etat.session(st)
r = etat.client(st).get("/performance", session)
if not r.ok:
    etat.erreur(st, r, "performance")
colonnes = st.columns(2)
protocoles = colonnes[0].multiselect("Protocoles", r.donnees["protocoles"], default=r.donnees["protocoles"],
                                     format_func=lambda x: libelles.NOMS_PROTOCOLES.get(x, x))
cultures = sorted({ligne["culture"] for ligne in r.donnees["lignes"]} - {libelles.CULTURE_TOUTES})
choix = colonnes[1].selectbox("Culture", [libelles.LIBELLE_TOUTES, *cultures])
culture = libelles.CULTURE_TOUTES if choix == libelles.LIBELLE_TOUTES else choix
table = libelles.tableau_performance(r.donnees, protocoles, culture)
if table.empty:
    st.info("Aucune métrique pour ces filtres.")
else:
    st.dataframe(table, hide_index=True, use_container_width=True)
st.caption(libelles.source_performance(r.donnees))
st.caption("La campagne 2025 (protocole T) reste scellée jusqu'à l'évaluation finale unique : elle n'est jamais "
           "affichée. Une erreur plus petite est meilleure ; la couverture visée de l'intervalle est 80 %.")
