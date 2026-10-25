"""Tests des protocoles préenregistrés (décision D-03 ; CdC §7.2 et §12.2)."""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agroprevision.partitions import (  # noqa: E402
    N_PLIS,
    affecter_plis_departements,
    construire_manifeste,
    empreinte,
    ensembles,
    ensembles_de_reglage,
    ensembles_sans_annee,
    plis_aleatoires,
)

PROPRE = Path(__file__).resolve().parents[1] / "data" / "clean" / "parcelles_clean.csv"


@pytest.fixture(scope="module")
def jeu() -> tuple[pd.DataFrame, pd.DataFrame]:
    parcelles = pd.read_csv(PROPRE)
    return parcelles.set_index("id_obs"), construire_manifeste(parcelles)


def tous_les_ensembles(manifeste):
    yield "T", None, *ensembles(manifeste, "T")
    yield "D", None, *ensembles(manifeste, "D")
    for proto in ("S", "R", "ST"):
        for pli in range(1, N_PLIS + 1):
            yield proto, pli, *ensembles(manifeste, proto, pli)


def test_2025_jamais_en_apprentissage(jeu):
    p, m = jeu
    for proto, pli, app, _ in tous_les_ensembles(m):
        assert (p.loc[app, "annee"] != 2025).all(), (proto, pli)


def test_cible_non_exploitable_jamais_utilisee(jeu):
    p, m = jeu
    for proto, pli, app, test in tous_les_ensembles(m):
        assert p.loc[app.union(test), "rendement_exploitable"].all(), (proto, pli)


def test_protocole_temporel(jeu):
    p, m = jeu
    app, test = ensembles(m, "T")
    assert set(p.loc[app, "annee"]) == {2022, 2023, 2024} and set(p.loc[test, "annee"]) == {2025}


def test_protocole_annee_seche(jeu):
    p, m = jeu
    app, test = ensembles(m, "D")
    assert set(p.loc[app, "annee"]) == {2022, 2024} and set(p.loc[test, "annee"]) == {2023}


@pytest.mark.parametrize("proto", ["S", "ST"])
def test_spatial_sans_fuite_de_parcelle_ni_de_departement(jeu, proto):
    p, m = jeu
    for pli in range(1, N_PLIS + 1):
        app, test = ensembles(m, proto, pli)
        assert not set(p.loc[app, "departement"]) & set(p.loc[test, "departement"])
        assert not set(p.loc[app, "parcelle_id"]) & set(p.loc[test, "parcelle_id"])


def test_spatiotemporel_annees(jeu):
    p, m = jeu
    for pli in range(1, N_PLIS + 1):
        app, test = ensembles(m, "ST", pli)
        assert set(p.loc[app, "annee"]) <= {2022, 2023} and set(p.loc[test, "annee"]) == {2024}


def test_aleatoire_memes_observations_que_spatial(jeu):
    _, m = jeu
    for pli in range(1, N_PLIS + 1):
        s = ensembles(m, "S", pli)
        r = ensembles(m, "R", pli)
        assert s[0].union(s[1]).equals(r[0].union(r[1]))


def test_couverture_des_plis(jeu):
    p, m = jeu
    tests_s = [set(p.loc[ensembles(m, "S", k)[1], "departement"]) for k in range(1, N_PLIS + 1)]
    assert all(len(d) == 2 for d in tests_s)                    # 2 départements par pli
    assert sorted(dep for d in tests_s for dep in d) == sorted(p["departement"].unique())


def test_affectation_deterministe():
    tailles = pd.Series({"A": 10, "B": 9, "C": 3, "D": 2})
    assert affecter_plis_departements(tailles, 2) == {"A": 1, "B": 2, "C": 2, "D": 1}
    assert affecter_plis_departements(tailles, 2) == affecter_plis_departements(tailles.iloc[::-1], 2)


def test_plis_aleatoires_reproductibles_et_equilibres():
    a, b = plis_aleatoires(100), plis_aleatoires(100)
    assert (a == b).all()
    assert sorted(pd.Series(a).value_counts()) == [16, 16, 17, 17, 17, 17]


def test_protocole_inconnu_ou_pli_manquant(jeu):
    _, m = jeu
    with pytest.raises(ValueError):
        ensembles(m, "S")
    with pytest.raises(ValueError):
        ensembles(m, "X", 1)


def test_manifeste_reconstruit_identique_au_preenregistrement():
    """Addendum du 25/10 : le parcelles_clean.csv régénéré redonne exactement le manifeste préenregistré.

    Le manifeste a été écrit sous Windows (fins de ligne CRLF) : on compare le CONTENU ligne à ligne,
    comme --verifier, et on vérifie à part que les octets préenregistrés n'ont pas changé.
    """
    manifeste = Path(__file__).resolve().parents[1] / "docs" / "protocoles" / "partitions.csv"
    reconstruit = construire_manifeste(pd.read_csv(PROPRE)).to_csv(index=False, lineterminator="\n")
    assert reconstruit.splitlines() == manifeste.read_text(encoding="utf-8").splitlines()
    assert empreinte(manifeste) == "a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058"


@pytest.mark.parametrize("proto", ["S", "R"])
def test_reglage_sans_annee_seche(jeu, proto):
    """A3 : (a) aucune ligne de 2023 après filtrage ; (b) ensembles non filtrés inchangés."""
    p, m = jeu
    avant = [ensembles(m, proto, k) for k in range(1, N_PLIS + 1)]
    for k in range(1, N_PLIS + 1):
        app, test = ensembles_sans_annee(m, proto, k, annee_exclue=2023)
        assert (p.loc[app.union(test), "annee"] != 2023).all()
        app0, test0 = avant[k - 1]
        assert set(app) == {i for i in app0 if p.loc[i, "annee"] != 2023}
        assert set(test) == {i for i in test0 if p.loc[i, "annee"] != 2023}
    apres = [ensembles(m, proto, k) for k in range(1, N_PLIS + 1)]
    assert all(a[0].equals(b[0]) and a[1].equals(b[1]) for a, b in zip(avant, apres))


def test_filtrage_par_annee_refuse_hors_s_et_r(jeu):
    _, m = jeu
    with pytest.raises(ValueError):
        ensembles_sans_annee(m, "ST", 1, annee_exclue=2023)


@pytest.mark.parametrize("proto", ["S", "R"])
def test_ensembles_de_reglage_sans_2023_pour_d(jeu, proto):
    """B0c : réglage pour D -> aucune ligne de 2023 ; réglage pour T -> ensembles inchangés."""
    p, m = jeu
    for k in range(1, N_PLIS + 1):
        app, test = ensembles_de_reglage(m, proto, k, protocole_evalue="D")
        assert (p.loc[app.union(test), "annee"] != 2023).all()
        app_t, test_t = ensembles_de_reglage(m, proto, k, protocole_evalue="T")
        ref_app, ref_test = ensembles(m, proto, k)
        assert app_t.equals(ref_app) and test_t.equals(ref_test)
