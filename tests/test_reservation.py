import pytest
from reservation import CAPACITE_MAX, peut_reserver, reserver


def test_reservation_acceptee_pour_8_personnes():
    assert peut_reserver(8) is True
    resultat = reserver("Salle A", 8)
    assert resultat["statut"] == "confirmée"
    assert resultat["personnes"] == 8


def test_reservation_refusee_au_dela_de_la_capacite():
    assert peut_reserver(CAPACITE_MAX + 1) is False
    with pytest.raises(ValueError, match="ne peut pas accueillir"):
        reserver("Salle A", 9)


def test_nombre_invalide_rejete():
    with pytest.raises(ValueError):
        peut_reserver(0)
    with pytest.raises(ValueError):
        peut_reserver(-2)


def test_salle_vide_rejetee():
    with pytest.raises(ValueError):
        reserver("  ", 3)
