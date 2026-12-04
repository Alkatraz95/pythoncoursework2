"""Тесты хранилища JSONSaver."""
import json

import pytest

from src.aeroplane import Aeroplane
from src.json_saver import JSONSaver


@pytest.fixture
def saver(tmp_path) -> JSONSaver:
    return JSONSaver(str(tmp_path / "aeroplanes.json"))


@pytest.fixture
def plane() -> Aeroplane:
    return Aeroplane("UAL1621", "United States", 268.79, 10203.18)


class TestJSONSaver:
    def test_creates_file_with_empty_list(self, tmp_path):
        path = tmp_path / "aeroplanes.json"
        JSONSaver(str(path))
        assert json.loads(path.read_text(encoding="utf-8")) == []

    def test_add_data(self, saver, plane, tmp_path):
        saver.add_data(plane)
        data = json.loads(
            (tmp_path / "aeroplanes.json").read_text(encoding="utf-8")
        )
        assert len(data) == 1
        assert data[0]["callsign"] == "UAL1621"

    def test_add_wrong_type_is_ignored(self, saver, capsys):
        saver.add_data("не самолёт")
        assert saver.get_data() == []
        assert "только объекты Aeroplane" in capsys.readouterr().out

    def test_get_data_all(self, saver, plane):
        saver.add_data(plane)
        assert len(saver.get_data()) == 1

    def test_get_data_filter_by_country(self, saver):
        saver.add_data(Aeroplane("AAA", "Spain", 100, 500))
        saver.add_data(Aeroplane("BBB", "France", 100, 500))
        result = saver.get_data(country="spain")
        assert len(result) == 1
        assert result[0]["origin_country"] == "Spain"

    def test_delete_data(self, saver, plane):
        saver.add_data(plane)
        assert saver.delete_data("UAL1621") is True
        assert saver.get_data() == []

    def test_delete_missing_returns_false(self, saver, plane, capsys):
        saver.add_data(plane)
        assert saver.delete_data("NOPE") is False
        assert len(saver.get_data()) == 1
        assert "не найден" in capsys.readouterr().out

    def test_corrupted_file_returns_empty(self, tmp_path, capsys):
        (tmp_path / "aeroplanes.json").write_text("{битый json", encoding="utf-8")
        saver = JSONSaver(str(tmp_path / "aeroplanes.json"))
        assert saver.get_data() == []
        assert "не удалось прочитать" in capsys.readouterr().out.lower()

    def test_connect_to_database_stub(self, saver):
        with pytest.raises(NotImplementedError):
            saver.connect_to_database()

    def test_create_table_stub(self, saver):
        with pytest.raises(NotImplementedError):
            saver.create_table()
