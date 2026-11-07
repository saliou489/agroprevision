"""Captures L8 automatiques (consigne 37) : Playwright et Chromium, hors de l'application, 0 appel à Google.

* Mots de passe lus dans l'environnement, jamais affichés ni écrits : AGRO_MDP_TECHNICIEN, AGRO_MDP_DATASCIENTIST
  (ou AGRO_MDP_CAPTURES pour tous les comptes). `config/comptes_demo.json` ne contient que des hachages.
* Après chaque écran de l'Assistant, le compteur « Appels réels à Google cette session » est relevé ; s'il dépasse 0,
  tout s'arrête (code de sortie 2).
* Jamais de rechargement entre deux écrans d'une même session : navigation par le menu de gauche.
* C09 n'est posée que si --c09-en-cache est donné (la présence de la question dans le cache se vérifie avant, à part).
* C02 arrête puis relance le conteneur de l'API (--conteneur-api), et vérifie que la connexion remarche.

Usage : python scripts/captures_l8.py [--url http://127.0.0.1:8511] [--conteneur-api agroprevision-api-1]
        [--seulement C03,C07] [--c09-en-cache]
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import Browser, Page, sync_playwright

RACINE = Path(__file__).resolve().parents[1]
SORTIE = RACINE / "docs" / "livrables" / "captures"
FENETRE = {"width": 1600, "height": 1000}
FENETRE_C07 = {"width": 1920, "height": 1000}
Q_C08 = ("Quel taux de germination faut-il au minimum pour utiliser un stock de graines d'arachide "
         "comme semences ?")
Q_C10 = "Quelle densité de semis est recommandée pour le mil ?"
Q_C11 = "Mon numéro est le 77 123 45 67, quel engrais pour le mil ?"
COMPTEUR = re.compile(r"Appels réels à Google cette session : (\d+)")


class ArretCompteur(SystemExit):
    pass


def mot_de_passe(role: str) -> str:
    valeur = os.environ.get(f"AGRO_MDP_{role.upper()}") or os.environ.get("AGRO_MDP_CAPTURES")
    if not valeur:
        raise SystemExit(f"mot de passe absent : définir AGRO_MDP_{role.upper()} ou AGRO_MDP_CAPTURES")
    return valeur


def attendre(page: Page, texte: str | None = None, delai_ms: int = 30000) -> None:
    """Attend la fin du calcul Streamlit (et un texte, s'il est donné), puis laisse le rendu se stabiliser."""
    if texte:
        page.get_by_text(texte, exact=False).first.wait_for(timeout=delai_ms)
    page.wait_for_timeout(500)
    page.locator('[data-testid="stStatusWidget"]').wait_for(state="hidden", timeout=delai_ms)
    page.wait_for_timeout(1500)


def capturer(page: Page, nom: str, page_entiere: bool = False, souris: bool = True) -> Path:
    """Page seule (pas de barre d'adresse). Page entière : la fenêtre est agrandie à la hauteur du contenu."""
    SORTIE.mkdir(parents=True, exist_ok=True)
    chemin = SORTIE / f"{nom}.png"
    if page_entiere:
        largeur = page.viewport_size["width"] if page.viewport_size else FENETRE_C07["width"]
        hauteur = page.evaluate("""() => { const m = document.querySelector('[data-testid="stMain"]');
            return Math.max(m ? m.scrollHeight : 0, document.documentElement.scrollHeight); }""")
        page.set_viewport_size({"width": largeur, "height": int(hauteur) + 40})
        page.wait_for_timeout(1500)
    if souris:
        page.mouse.move(5, 5)                           # pas de barre d'outils de tableau au survol
        page.wait_for_timeout(500)
    page.screenshot(path=str(chemin))
    print(f"capture : {chemin.relative_to(RACINE).as_posix()}")
    return chemin


def connecter(navigateur: Browser, url: str, identifiant: str, role: str, fenetre: dict | None = None) -> Page:
    page = navigateur.new_page(viewport=fenetre or FENETRE)
    page.goto(url)
    attendre(page, "Se connecter")
    page.get_by_label("Identifiant").fill(identifiant)
    page.get_by_label("Mot de passe").fill(mot_de_passe(role))
    page.get_by_role("button", name="Se connecter").click()
    attendre(page, "Bienvenue")
    return page


def menu(page: Page, titre: str, texte_attendu: str) -> None:
    page.locator('[data-testid="stSidebarNav"]').get_by_role("link", name=titre, exact=True).click()
    attendre(page, texte_attendu)


def choisir(page: Page, libelle: str, option: str) -> None:
    page.locator('[data-testid="stSelectbox"]').filter(has_text=libelle).first.click()
    page.get_by_role("option", name=option, exact=True).click()
    attendre(page)


def date_(page: Page, libelle: str, valeur: str) -> None:
    """Champ date en segments (jour, mois, année) : chaque segment est saisi, puis le champ est quitté."""
    jour, mois, annee = valeur.split("/")
    for segment, chiffres in (("day", jour), ("month", mois), ("year", annee)):
        champ = page.get_by_role("spinbutton", name=f"{segment}, {libelle}")
        if champ.get_attribute("aria-valuenow") == str(int(chiffres)):
            continue
        champ.click()
        page.keyboard.type(chiffres)
    page.keyboard.press("Escape")                       # ferme le calendrier
    page.locator("h1").first.click()                    # quitte le champ : la date est envoyée
    attendre(page)


def compteur(page: Page) -> int:
    texte = page.get_by_text("Appels réels à Google cette session").first.inner_text()
    m = COMPTEUR.search(texte)
    n = int(m.group(1)) if m else -1
    print(f"compteur d'appels : {n}")
    if n != 0:
        raise ArretCompteur(2)
    return n


def poser(page: Page, question: str, attendu: str) -> None:
    compteur(page)
    page.get_by_placeholder("Votre question").fill(question)
    page.get_by_placeholder("Votre question").press("Enter")
    attendre(page, attendu, delai_ms=120000)
    compteur(page)


def technicien(navigateur: Browser, url: str, voulues: set[str], c09: bool) -> list[str]:
    reportees: list[str] = []
    page = connecter(navigateur, url, "demo.technicien", "technicien")
    if voulues & {"C03", "C04"}:
        menu(page, "Parcelles", "Parcelles : rendement prévu")
        choisir(page, "Coopérative", "COOP-KAO-02")
        choisir(page, "Campagne", "2024")
        date_(page, "Date de la prévision", "31/10/2024")
        capturer(page, "C03_parcelles")
        date_(page, "Date de la prévision", "15/08/2024")
        page.get_by_text(re.compile(r"dont [1-9][0-9]* sans prévision possible")).first.wait_for(timeout=30000)
        grille = page.locator('[data-testid="stDataFrame"]').first.bounding_box()
        assert grille is not None
        x, y = grille["x"] + grille["width"] - 50, grille["y"] + 53            # « Remarque », 1re ligne
        page.mouse.move(x, y)
        page.wait_for_timeout(2000)
        page.mouse.click(x, y)
        page.wait_for_timeout(800)
        page.keyboard.press("Enter")                                            # texte entier, lecture seule
        page.wait_for_timeout(1500)
        capturer(page, "C04_parcelles_sans_prevision", souris=False)
    if "C06" in voulues:
        menu(page, "Courbe NDVI", "Date (la courbe s'arrête")
        choisir(page, "Campagne", "2024")
        choisir(page, "Coopérative", "COOP-KAO-02")
        date_(page, "Date (la courbe s'arrête à cette date)", "31/10/2024")
        page.locator(".js-plotly-plot").first.wait_for(timeout=30000)
        attendre(page, "parcelle(s)")
        capturer(page, "C06_courbe_ndvi")
    if voulues & {"C09", "C10", "C11"}:
        menu(page, "Assistant", "Assistant agronomique")
        attendre(page, "Appels réels à Google cette session", delai_ms=180000)
        compteur(page)
        if "C09" in voulues:
            if c09:
                poser(page, Q_C08, "Réponse mémorisée")
                capturer(page, "C09_assistant_reponse_memorisee")
            else:
                reportees.append("C09")
                print("C09 reportée : la question de C08 n'est pas dans le cache")
        if "C10" in voulues:
            page.get_by_text("Forcer le mode de secours").click()
            attendre(page)
            poser(page, Q_C10, "Mode de secours FORCÉ")
            capturer(page, "C10_assistant_mode_de_secours")
            page.get_by_text("Forcer le mode de secours").click()          # désactivé avant C11
            attendre(page)
        if "C11" in voulues:
            interrupteur = page.locator('[data-testid="stCheckbox"] input').first   # interrupteur st.toggle
            if interrupteur.is_checked():
                raise SystemExit("mode de secours encore activé : C11 non posée")
            poser(page, Q_C11, "donnée personnelle")
            capturer(page, "C11_assistant_refus_donnee_personnelle")
            page.get_by_text("Appels réels à Google cette session").first.scroll_into_view_if_needed()
            page.wait_for_timeout(800)
            capturer(page, "C11b_assistant_compteur_apres_refus")               # compteur et interrupteur
    page.close()
    return reportees


def data_scientist(navigateur: Browser, url: str) -> None:
    page = connecter(navigateur, url, "demo.datascientist", "datascientist", FENETRE_C07)
    menu(page, "Performance", "Performance des modèles")
    attendre(page, "Source :")
    capturer(page, "C07_performance", page_entiere=True)          # filtres, source, phrase sur 2025
    page.set_viewport_size(FENETRE_C07)
    grille = page.locator('[data-testid="stDataFrame"]').first
    grille.hover()
    page.wait_for_timeout(800)
    page.locator('[data-testid="stElementToolbar"] button').last.click()   # plein écran : les 19 lignes
    page.wait_for_timeout(2000)
    capturer(page, "C07b_performance_tableau_gauche")
    page.mouse.move(900, 400)
    page.mouse.wheel(3000, 0)                                               # colonnes de droite
    page.wait_for_timeout(1500)
    capturer(page, "C07c_performance_tableau_droite")
    page.close()


def api_arretee(navigateur: Browser, url: str, conteneur: str) -> None:
    subprocess.run(["docker", "stop", conteneur], check=True, capture_output=True)
    try:
        page = navigateur.new_page(viewport=FENETRE)
        page.goto(url)
        attendre(page, "Se connecter")
        page.get_by_label("Identifiant").fill("demo.technicien")
        page.get_by_label("Mot de passe").fill(mot_de_passe("technicien"))
        page.get_by_role("button", name="Se connecter").click()
        attendre(page, "ne répond pas", delai_ms=60000)
        capturer(page, "C02_connexion_api_arretee")
        page.close()
    finally:
        subprocess.run(["docker", "start", conteneur], check=True, capture_output=True)
    for _ in range(60):                                        # santé de l'API, puis nouvelle connexion
        etat = subprocess.run(["docker", "inspect", "-f", "{{.State.Health.Status}}", conteneur],
                              capture_output=True, text=True).stdout.strip()
        if etat == "healthy":
            break
        time.sleep(2)
    page = connecter(navigateur, url, "demo.technicien", "technicien")
    print("connexion après relance de l'API : ok")
    page.close()


def main(argv: list[str] | None = None) -> int:
    a = argparse.ArgumentParser()
    a.add_argument("--url", default="http://127.0.0.1:8511")
    a.add_argument("--conteneur-api", default="agroprevision-api-1")
    a.add_argument("--seulement", default="C03,C04,C06,C07,C09,C10,C11,C02")
    a.add_argument("--c09-en-cache", action="store_true")
    args = a.parse_args(argv)
    voulues = set(args.seulement.split(","))
    reportees: list[str] = []
    with sync_playwright() as p:
        navigateur = p.chromium.launch()
        try:
            if voulues & {"C03", "C04", "C06", "C09", "C10", "C11"}:
                reportees += technicien(navigateur, args.url, voulues, args.c09_en_cache)
            if "C07" in voulues:
                data_scientist(navigateur, args.url)
            if "C02" in voulues:
                api_arretee(navigateur, args.url, args.conteneur_api)
        except ArretCompteur:
            print("ARRÊT : le compteur d'appels à Google a dépassé 0")
            return 2
        finally:
            navigateur.close()
    print("reportées :", ", ".join(reportees) or "aucune")
    return 0


if __name__ == "__main__":
    sys.exit(main())
