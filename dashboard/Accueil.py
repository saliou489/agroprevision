"""Page d'accueil : connexion à l'API (jeton gardé en mémoire de session seulement) et état du service."""

import streamlit as st

from agroprevision.interface import etat

st.set_page_config(page_title="AgroPrévision", layout="wide")
st.title("AgroPrévision : prévision des rendements et assistant agronomique")

client = etat.client(st)
sante = client.sante()
if not sante.ok:
    etat.erreur(st, sante, "sante")
if not sante.donnees.get("paquet_charge"):
    st.warning("L'API répond, mais aucun modèle de prévision n'est chargé : les prévisions sont indisponibles.")

session = st.session_state.get("session")
if session is not None:
    st.success(f"Connecté : {session.identifiant} ({etat.ROLES_LISIBLES.get(session.role, session.role)}).")
    if st.button("Se déconnecter"):
        del st.session_state["session"]
        st.session_state.pop("assistant", None)
        st.rerun()
else:
    with st.form("connexion"):
        identifiant = st.text_input("Identifiant")
        mot_de_passe = st.text_input("Mot de passe", type="password")
        envoyer = st.form_submit_button("Se connecter")
    if envoyer:
        nouvelle, message = client.connexion(identifiant, mot_de_passe)
        if nouvelle is None:
            st.error(message)
        else:
            st.session_state["session"] = nouvelle
            st.rerun()

st.markdown(
    "**Pages** :\n"
    "- **Assistant** : questions sur les documents agronomiques et sur vos parcelles, avec les sources ;\n"
    "- **Parcelles** : rendement prévu et intervalle probable de chaque parcelle d'une coopérative ;\n"
    "- **Courbe NDVI** : végétation d'une parcelle comparée à la moyenne de sa culture ;\n"
    "- **Performance** : erreurs des modèles sur les campagnes 2022 à 2024 (la campagne 2025 reste scellée).\n\n"
    "Tous les chiffres affichés viennent de l'API de prévision ; l'interface n'en calcule aucun.")
