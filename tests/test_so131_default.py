"""SO-131 / UNNE-1B / HADES-E2 (AMSAT-EA, NORAD 101101) vem marcado por padrão (operador, 07/12/2026)."""
import json

from sat_tool import catalog
from sat_tool.config import Config, DEFAULT_SATELLITES, SO131_NORAD
from sat_tool.profile import CANDIDATES


def test_new_install_has_so131(tmp_path):
    assert SO131_NORAD == "101101" and SO131_NORAD in DEFAULT_SATELLITES
    assert SO131_NORAD in Config(tmp_path).values["satellite_selection"]
    assert CANDIDATES[SO131_NORAD]["modes"] == ("FM",)


def test_search_finds_so131_by_every_name():
    text = catalog.satellite_search_text(SO131_NORAD, {"OBJECT_NAME": "UNNE-1B (HADES-E2)"})
    for name in ("SO-131", "so131", "UNNE-1B", "HADES-E2", "101101"):
        assert catalog.normalized_satellite_search(name) in text


def test_existing_selection_gains_so131_once_without_unchecking_anything(tmp_path):
    (tmp_path / "settings.json").write_text(json.dumps({
        "satellite_selection": ["25544", "67287"], "default_satellites_v1316_migrated": True,
        "luca1_default_v196_migrated": True, "named_defaults_applied": []}))
    cfg = Config(tmp_path)
    assert cfg.values["satellite_selection"] == ["25544", "67287", "101101"]
    assert "HADES-E2" in cfg.values["named_defaults_applied"]       # mesmo satélite: o nome não remarca depois
    cfg.values["satellite_selection"] = ["25544"]                   # operador desmarca depois
    cfg.save()
    assert Config(tmp_path).values["satellite_selection"] == ["25544"]


def test_already_checked_is_not_duplicated(tmp_path):
    (tmp_path / "settings.json").write_text(json.dumps({
        "satellite_selection": ["101101", "25544"], "default_satellites_v1316_migrated": True,
        "luca1_default_v196_migrated": True}))
    assert Config(tmp_path).values["satellite_selection"] == ["101101", "25544"]


def test_automatic_selection_is_left_alone(tmp_path):
    (tmp_path / "settings.json").write_text(json.dumps({"satellite_selection": None}))
    assert Config(tmp_path).values["satellite_selection"] is None
