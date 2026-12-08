"""Smoke tests: no GUI, no admin rights, nothing is changed in Windows."""
import importlib
import pkgutil

import pytest

import core


def test_all_core_modules_import():
    failed = []
    for mod in pkgutil.walk_packages(core.__path__, "core."):
        try:
            importlib.import_module(mod.name)
        except Exception as exc:  # report every broken module at once
            failed.append(f"{mod.name}: {exc!r}")
    assert not failed, failed


@pytest.mark.parametrize("value, expected", [
    (0, "0 Б"),
    (1023, "1023 Б"),
    (1024, "1 КБ"),
    (1024 ** 2, "1.0 МБ"),
    (1.5 * 1024 ** 3, "1.5 ГБ"),
    (1024 ** 5, "1.0 ПБ"),
])
def test_human_bytes(value, expected):
    from core.util import human_bytes
    assert human_bytes(value) == expected


def test_profiles_are_consistent():
    from core import profiles
    keys = [p.key for p in profiles.PROFILES]
    assert keys and len(keys) == len(set(keys))
    for key in keys:
        assert profiles.by_key(key).key == key
    assert profiles.by_key("no-such-profile") is None


def test_advice_summary_line():
    from core.advisor import CRITICAL, IMPORTANT, NICE, Advice, summary_line
    assert "Замечаний нет" in summary_line([])
    advice = [Advice("a", "", "t", "x", CRITICAL), Advice("b", "", "t", "x", IMPORTANT),
              Advice("c", "", "t", "x", NICE)]
    line = summary_line(advice)
    assert "срочных 1" in line and "важных 1" in line and "мелочей 1" in line
