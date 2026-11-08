"""Entrée de l'interface : connexion d'abord, puis accueil et menu des pages (jeton en mémoire de session seulement).

Sans session, seul l'écran de connexion existe : le menu est masqué et aucun appel de données n'est fait.
"""

import streamlit as st

from agroprevision.interface import etat, libelles, style

st.set_page_config(page_title="AgroPrévision", layout="wide")
style.appliquer(st)


def ecran_connexion() -> None:
    client = etat.client(st)
    _, centre, _ = st.columns([1, 2, 1])
    with centre:
        st.title("AgroPrévision")
        st.write("Prévision des rendements et assistant agronomique.")
        with st.form("connexion"):
            identifiant = st.text_input("Identifiant")
            mot_de_passe = st.text_input("Mot de passe", type="password")
            envoyer = st.form_submit_button("Se connecter", type="primary")
        if envoyer:
            nouvelle, message = client.connexion(identifiant, mot_de_passe)
            if nouvelle is None:
                st.error(message)
            else:
                st.session_state["session"] = nouvelle
                st.rerun()


def ecran_accueil() -> None:
    session = st.session_state["session"]
    st.title("AgroPrévision")
    st.subheader(f"Bienvenue, {session.identifiant}")
    st.write(f"Rôle : {etat.ROLES_LISIBLES.get(session.role, session.role)}.")
    if st.button("Se déconnecter"):
        del st.session_state["session"]
        st.session_state.pop("assistant", None)
        st.rerun()
    st.markdown(
        "**Pages** :\n"
        "- **Assistant** : questions sur les documents agronomiques et sur vos parcelles, avec les sources ;\n"
        "- **Parcelles** : rendement prévu et intervalle probable de chaque parcelle d'une coopérative ;\n"
        "- **Courbe NDVI** : végétation d'une parcelle comparée à la moyenne de sa culture ;\n"
        "- **Performance** : erreurs des modèles sur les campagnes 2022 à 2024.")
    st.write(libelles.MENTION_2025)
    st.write("Tous les chiffres affichés viennent de l'API de prévision ; l'interface n'en calcule aucun.")
    st.subheader("État du service")
    sante = etat.client(st).sante()
    if not sante.ok:
        etat.erreur(st, sante, "sante")
    if sante.donnees.get("paquet_charge"):
        st.write(f"Service de prévision disponible, modèle : {sante.donnees.get('version_modele')}.")
    else:
        style.bandeau(st, "L'API répond, mais aucun modèle de prévision n'est chargé : les prévisions sont indisponibles.")


if st.session_state.get("session") is None:
    st.navigation([st.Page(ecran_connexion, title="Connexion", url_path="", default=True)]).run()
else:
    st.navigation([st.Page(ecran_accueil, title="Accueil", default=True),
                   st.Page("pages/1_Assistant.py", title="Assistant", url_path="Assistant"),
                   st.Page("pages/2_Parcelles.py", title="Parcelles", url_path="Parcelles"),
                   st.Page("pages/3_Courbe_NDVI.py", title="Courbe NDVI", url_path="Courbe_NDVI"),
                   st.Page("pages/4_Performance.py", title="Performance", url_path="Performance")]).run()
