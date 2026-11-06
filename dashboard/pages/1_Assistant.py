"""Page « Assistant » (EF-34, US26) : réponses sourcées et états d'honnêteté écrits en toutes lettres."""

import streamlit as st

from agroprevision.interface import etat, style

st.set_page_config(page_title="AgroPrévision : assistant", layout="wide")
st.title("Assistant agronomique")
session = etat.session(st)
assistant = etat.assistant(st)

st.caption(assistant.etat_quota())
forcer = st.toggle("Forcer le mode de secours (répétition : rien n'est envoyé à Google)")
st.caption("Les réponses s'appuient sur les documents cités ; un chiffre de parcelle vient du modèle de prévision. "
           "Ne saisissez ni numéro de téléphone ni adresse électronique.")

for question, affichage in assistant.historique:
    with st.chat_message("user"):
        st.write(question)
    with st.chat_message("assistant"):
        for mention in affichage.mentions:
            style.bandeau(st, mention)
        if affichage.texte:
            st.markdown(affichage.texte)
        if affichage.sources:
            st.markdown("**Sources :**\n" + "\n".join(f"- {s}" for s in affichage.sources))
        elif affichage.etat == "reponse":
            st.caption("Aucune source documentaire pour cette réponse.")

question = st.chat_input("Votre question")
if question:
    with st.spinner("Recherche de la réponse…"):
        assistant.poser(question, session.jeton, forcer_secours=forcer)
    st.rerun()
