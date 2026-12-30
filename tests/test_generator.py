"""Saved and imported themes: names, colors, duplicates."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from textual.app import App

from textual_themes import RETRO_THEME_NAMES, RETRO_THEMES, demo, generator
from textual_themes.generator import (
    generate_random_theme,
    load_saved_themes,
    save_theme,
    theme_from_dict,
    theme_to_dict,
)


@pytest.fixture(autouse=True)
def saved_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path / "home" / "saved"
    monkeypatch.setattr(generator, "SAVED_DIR", path)
    return path


def test_every_theme_survives_a_round_trip() -> None:
    for theme in [*RETRO_THEMES, *(generate_random_theme(dark=bool(i % 2)) for i in range(20))]:
        save_theme(theme)
        assert theme_to_dict(theme_from_dict(theme_to_dict(theme))) == theme_to_dict(theme)
    assert {theme.name for theme in load_saved_themes()} >= set(RETRO_THEME_NAMES)


@pytest.mark.parametrize(
    ("key", "value"), [("name", "../../ausbruch"), ("name", "x[/b]"), ("name", ""), ("primary", "blau")]
)
def test_invalid_import_is_rejected(key: str, value: str) -> None:
    data = theme_to_dict(RETRO_THEMES[0])
    data[key] = value
    with pytest.raises(ValueError, match="Invalid"):
        theme_from_dict(data)


@pytest.mark.asyncio
async def test_demo_shows_a_rejected_import_instead_of_crashing(tmp_path: Path) -> None:
    file = tmp_path / "[x].json"
    file.write_text(json.dumps({**theme_to_dict(RETRO_THEMES[0]), "name": "x[/b]"}), encoding="utf-8")
    app = demo.ThemeDemoApp()
    async with app.run_test() as pilot:
        app._on_theme_file_picked(file)
        await pilot.pause()
        assert any("x[/b]" in line for line in app._log_history)


def test_saved_builtin_theme_is_not_listed_twice() -> None:
    save_theme(RETRO_THEMES[1])
    names = demo.ThemeDemoApp()._all_theme_names
    assert len(names) == len(set(names))


def test_demo_does_not_shadow_a_textual_method() -> None:
    assert demo.ThemeDemoApp._log is App._log
