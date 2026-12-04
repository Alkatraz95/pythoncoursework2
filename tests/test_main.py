"""Тесты функций взаимодействия с пользователем."""
import pytest

from main import (
    filter_aeroplanes,
    get_aeroplanes_by_altitude,
    get_top_aeroplanes,
    sort_aeroplanes,
    user_interaction,
)
from src.aeroplane import Aeroplane
from src.api import AeroplanesAPI


def make_plane(callsign, country, velocity, altitude):
    return Aeroplane(callsign, country, velocity, altitude)


@pytest.fixture
def fleet() -> list:
    return [
        make_plane("AAA", "Spain", 200, 1000),
        make_plane("BBB", "France", 300, 5000),
        make_plane("CCC", "Spain", 100, 2000),
    ]


class TestHelpers:
    def test_filter_no_words(self, fleet):
        assert filter_aeroplanes(fleet, []) == fleet

    def test_filter_by_word(self, fleet):
        result = filter_aeroplanes(fleet, ["spain"])
        assert len(result) == 2

    def test_filter_empty_words_raises(self):
        with pytest.raises(ValueError):
            filter_aeroplanes(["заглушка"], ["   "])

    def test_altitude_range(self, fleet):
        result = get_aeroplanes_by_altitude(fleet, "900 - 2500")
        assert sorted(p.callsign for p in result) == ["AAA", "CCC"]

    def test_altitude_empty_keeps_all(self, fleet):
        assert get_aeroplanes_by_altitude(fleet, "") == fleet

    def test_altitude_bad_format_raises(self, fleet):
        with pytest.raises(ValueError):
            get_aeroplanes_by_altitude(fleet, "много-мало")

    def test_altitude_min_greater_raises(self, fleet):
        with pytest.raises(ValueError):
            get_aeroplanes_by_altitude(fleet, "5000 - 100")

    def test_sort_desc(self, fleet):
        result = sort_aeroplanes(fleet)
        assert [p.baro_altitude for p in result] == [5000, 2000, 1000]

    def test_top(self, fleet):
        assert len(get_top_aeroplanes(fleet, 2)) == 2
        assert get_top_aeroplanes(fleet, 10) == fleet


class TestUserInteraction:
    def _run(self, monkeypatch, tmp_path, capsys, inputs, states):
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(
            AeroplanesAPI, "get_aeroplanes", lambda self, country: states
        )
        answers = iter(inputs)
        monkeypatch.setattr("builtins.input", lambda prompt="": next(answers))
        user_interaction()
        return capsys.readouterr().out

    def test_full_flow(self, monkeypatch, tmp_path, capsys):
        states = [[
            "abc", "TEST01", "Spain", None, None, None,
            None, 1200.0, False, 250.0,
        ]]
        out = self._run(
            monkeypatch, tmp_path, capsys,
            ["Spain", "1", "", "0 - 12000"], states,
        )
        assert "Сохранено самолётов: 1" in out
        assert "TEST01" in out

    def test_no_planes_found(self, monkeypatch, tmp_path, capsys):
        out = self._run(monkeypatch, tmp_path, capsys, ["Spain"], [])
        assert "Не удалось получить данные" in out

    def test_invalid_top_n(self, monkeypatch, tmp_path, capsys):
        states = [[
            "abc", "TEST01", "Spain", None, None, None,
            None, 1200.0, False, 250.0,
        ]]
        out = self._run(
            monkeypatch, tmp_path, capsys,
            ["Spain", "abc", "", ""], states,
        )
        assert "Ошибка ввода" in out
