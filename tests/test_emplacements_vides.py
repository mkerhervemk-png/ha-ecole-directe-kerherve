"""Tests autonomes des emplacements vides ÉcoleDirecte, sans aucune donnée réelle."""
from datetime import date, datetime
from zoneinfo import ZoneInfo

from custom_components.ecole_directe.entity_utils.planning import (
    bornes, cours, emplacement_vide, en_cours, prochain_jour,
)

TZ = ZoneInfo("Europe/Paris")


def lesson(**kw):
    return {
        "id": -123, "lesson": " ", "salle": "", "prof": "",
        "is_annule": False, "is_modifie": False, "dispense": 0,
        "start": datetime(2026, 1, 3, 8), "end": datetime(2026, 1, 3, 17, 15),
        **kw,
    }


def test_emplacement_vide_exclu():
    assert emplacement_vide(lesson())
    liste = cours({"eleve_timetable_1": [lesson()]}, "eleve", TZ)
    assert liste == []
    assert bornes(liste, date(2026, 1, 3)) == (None, None)
    assert en_cours(liste, datetime(2026, 1, 3, 10, tzinfo=TZ)) is None
    assert prochain_jour(liste, date(2026, 1, 2)) is None


def test_evenements_renseignes_negatifs_conserves():
    for titre in ("Stage", "Examen", "Mathématiques"):
        assert not emplacement_vide(lesson(lesson=titre))
        assert len(cours({"eleve_timetable_1": [lesson(lesson=titre)]}, "eleve", TZ)) == 1


def test_annulations_modifications_et_indices_reels_conserves():
    for details in ({"id": 1}, {"salle": "A12"}, {"prof": "Professeur fictif"},
                    {"is_annule": True}, {"is_modifie": True}, {"dispense": 1},
                    {"id": None}, {"id": "-123"}):
        assert not emplacement_vide(lesson(**details))


def test_cours_samedi_reel_conserve():
    liste = cours({"eleve_timetable_1": [lesson(), lesson(id=456, lesson="Examen")]}, "eleve", TZ)
    assert len(liste) == 1
    assert bornes(liste, date(2026, 1, 3))[0].hour == 8
