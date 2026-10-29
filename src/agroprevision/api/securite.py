"""Authentification JWT et contrôle d'accès par rôle (ENF-06, ROL-01 à ROL-05, ENF-07).

* La clé de signature est lue dans la variable d'environnement AGRO_JWT_CLE (jamais dans le dépôt) ;
  sans clé, ou avec une clé de moins de 32 caractères, l'API refuse de démarrer.
* Les comptes sont lus dans le fichier désigné par AGRO_COMPTES (mots de passe hachés par bcrypt).
  Aucune affectation technicien, producteur ou coopérative n'existe dans les données (D-14) : les comptes
  de démonstration sont FICTIFS (scripts/creer_comptes_demo.py, fichier jamais versionné).
* Le jeton ne porte que l'identifiant et le rôle ; le périmètre (coopératives, parcelles du producteur)
  est relu dans les comptes à chaque requête, jamais pris dans la requête ni dans le jeton (D-59).
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path

import bcrypt
import jwt

ROLES = ("technicien", "responsable_cooperative", "producteur", "data_scientist", "administrateur")
ROLES_ACCES_COMPLET = ("data_scientist", "administrateur")          # ROL-04, ROL-05
ROLES_DONNEES = ("technicien", "responsable_cooperative") + ROLES_ACCES_COMPLET   # listes par coopérative
ROLES_PREVISION = ROLES_DONNEES + ("producteur",)                  # producteur : SES parcelles seulement (D-59)
ALGORITHME = "HS256"
EMETTEUR = "agroprevision"
LONGUEUR_MIN_CLE = 32
DUREE_DEFAUT_MIN = 30


class ConfigurationInvalide(RuntimeError):
    """L'API ne démarre pas : variable d'environnement absente ou invalide."""


@dataclass(frozen=True)
class Compte:
    identifiant: str
    role: str
    hash: str
    cooperatives: tuple[str, ...] = field(default_factory=tuple)
    parcelles: tuple[str, ...] = field(default_factory=tuple)

    def voit_cooperative(self, cooperative: str) -> bool:
        """Périmètre : accès complet (ROL-04, ROL-05) ou coopératives affectées (ROL-01, ROL-02)."""
        if self.role in ROLES_ACCES_COMPLET:
            return True
        return self.role in ROLES_DONNEES and cooperative in self.cooperatives

    def voit_parcelle(self, parcelle_id: str, cooperative: str) -> bool:
        """Producteur : ses parcelles affectées dans le compte (D-59) ; autres rôles : par coopérative."""
        if self.role == "producteur":
            return parcelle_id in self.parcelles
        return self.voit_cooperative(cooperative)


def lire_cle(environ: dict[str, str] | None = None) -> str:
    cle = (os.environ if environ is None else environ).get("AGRO_JWT_CLE", "")
    if not cle:
        raise ConfigurationInvalide("AGRO_JWT_CLE absente : définissez la clé de signature des jetons dans "
                                    "l'environnement (voir .env.example) ; l'API ne démarre pas sans elle")
    if cle.startswith("a_remplacer"):
        raise ConfigurationInvalide("AGRO_JWT_CLE contient encore la valeur d'exemple de .env.example")
    if len(cle) < LONGUEUR_MIN_CLE:
        raise ConfigurationInvalide(f"AGRO_JWT_CLE trop courte (au moins {LONGUEUR_MIN_CLE} caractères)")
    return cle


def hacher(mot_de_passe: str, tours: int = 12) -> str:
    return bcrypt.hashpw(mot_de_passe.encode("utf-8"), bcrypt.gensalt(rounds=tours)).decode("ascii")


# Hachage factice : une connexion avec un identifiant inconnu coûte le même temps qu'un mauvais mot de passe.
_HASH_FACTICE = hacher("aucun-compte", tours=12)


def charger_comptes(chemin: str | Path | None) -> dict[str, Compte]:
    if not chemin:
        raise ConfigurationInvalide("AGRO_COMPTES absente : désignez le fichier des comptes "
                                    "(scripts/creer_comptes_demo.py en crée un, fictif)")
    try:
        brut = json.loads(Path(chemin).read_text(encoding="utf-8"))["comptes"]
    except (OSError, ValueError, KeyError) as erreur:
        raise ConfigurationInvalide(f"fichier des comptes illisible ({type(erreur).__name__})") from None
    comptes = {}
    for c in brut:
        if c["role"] not in ROLES:
            raise ConfigurationInvalide(f"rôle inconnu dans les comptes : {c['role']}")
        comptes[c["identifiant"]] = Compte(c["identifiant"], c["role"], c["hash"],
                                           tuple(c.get("cooperatives", [])), tuple(c.get("parcelles", [])))
    return comptes


def authentifier(comptes: dict[str, Compte], identifiant: str, mot_de_passe: str) -> Compte | None:
    compte = comptes.get(identifiant)
    hash_ = compte.hash if compte else _HASH_FACTICE
    ok = bcrypt.checkpw(mot_de_passe.encode("utf-8"), hash_.encode("ascii"))
    return compte if ok and compte else None


def creer_jeton(compte: Compte, cle: str, duree_min: int = DUREE_DEFAUT_MIN, maintenant: datetime | None = None) -> str:
    t = maintenant or datetime.now(timezone.utc)
    return jwt.encode({"sub": compte.identifiant, "role": compte.role, "iss": EMETTEUR, "iat": t,
                       "exp": t + timedelta(minutes=duree_min)}, cle, algorithm=ALGORITHME)


def lire_jeton(jeton: str, cle: str) -> dict:
    """Lève jwt.ExpiredSignatureError ou jwt.InvalidTokenError (algorithme imposé, exp et iss exigés)."""
    return jwt.decode(jeton, cle, algorithms=[ALGORITHME], issuer=EMETTEUR,
                      options={"require": ["exp", "iat", "sub", "role", "iss"]})
