"""Тесты AeroplanesAPI с моками сетевых запросов."""
from unittest.mock import MagicMock

import pytest
import requests

from src.api import AeroplanesAPI

FAKE_BBOX = ["35.9", "43.7", "-9.3", "3.3"]
FAKE_STATE = [
    "abc123", "TEST01", "Spain", None, None, None,
    None, 1000.0, False, 200.0,
]


def make_response(json_data) -> MagicMock:
    response = MagicMock()
    response.json.return_value = json_data
    response.raise_for_status.return_value = None
    return response


@pytest.fixture
def api() -> AeroplanesAPI:
    api = AeroplanesAPI()
    api._session = MagicMock()
    return api


class TestAeroplanesAPI:
    def test_get_country_coordinates(self, api):
        api._session.get.return_value = make_response(
            [{"boundingbox": FAKE_BBOX}]
        )
        assert api.get_country_coordinates("Spain") == [
            35.9, 43.7, -9.3, 3.3,
        ]

    def test_coordinates_empty_response(self, api):
        api._session.get.return_value = make_response([])
        assert api.get_country_coordinates("Atlantis") is None

    def test_coordinates_bad_json(self, api):
        response = MagicMock()
        response.json.side_effect = ValueError("не json")
        api._session.get.return_value = response
        assert api.get_country_coordinates("Spain") is None

    def test_network_error_returns_none(self, api):
        api._session.get.side_effect = requests.exceptions.ConnectionError("нет сети")
        assert api.get_country_coordinates("Spain") is None

    def test_get_aeroplanes(self, api):
        api._session.get.side_effect = [
            make_response([{"boundingbox": FAKE_BBOX}]),
            make_response({"time": 1, "states": [FAKE_STATE]}),
        ]
        assert api.get_aeroplanes("Spain") == [FAKE_STATE]

    def test_get_aeroplanes_no_states(self, api):
        api._session.get.side_effect = [
            make_response([{"boundingbox": FAKE_BBOX}]),
            make_response({"time": 1}),
        ]
        assert api.get_aeroplanes("Spain") == []

    def test_get_aeroplanes_network_error(self, api):
        api._session.get.side_effect = requests.exceptions.ConnectionError("нет сети")
        assert api.get_aeroplanes("Spain") == []
