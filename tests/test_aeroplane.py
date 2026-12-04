"""Тесты класса Aeroplane."""
import pytest

from src.aeroplane import Aeroplane


@pytest.fixture
def aeroplane() -> Aeroplane:
    return Aeroplane("UAL1621", "United States", 268.79, 10203.18, False)


def make_state(
    callsign="TEST01",
    country="Spain",
    altitude=1000.0,
    on_ground=False,
    velocity=200.0,
) -> list:
    """Строка ответа OpenSky в формате states."""
    return [
        "abc123", callsign, country, None, None, None,
        None, altitude, on_ground, velocity,
    ]


class TestAeroplane:
    def test_creation(self, aeroplane):
        assert aeroplane.callsign == "UAL1621"
        assert aeroplane.origin_country == "United States"
        assert aeroplane.velocity == 268.79
        assert aeroplane.baro_altitude == 10203.18
        assert aeroplane.on_ground is False

    def test_velocity_int_is_converted(self):
        plane = Aeroplane("AAA", "Spain", 100, 500)
        assert isinstance(plane.velocity, float)

    def test_empty_callsign_raises(self):
        with pytest.raises(ValueError):
            Aeroplane("   ", "Spain", 100, 500)

    def test_empty_country_raises(self):
        with pytest.raises(ValueError):
            Aeroplane("AAA", "", 100, 500)

    def test_velocity_wrong_type_raises(self):
        with pytest.raises(TypeError):
            Aeroplane("AAA", "Spain", "быстро", 500)

    def test_negative_velocity_raises(self):
        with pytest.raises(ValueError):
            Aeroplane("AAA", "Spain", -1, 500)

    def test_negative_altitude_raises(self):
        with pytest.raises(ValueError):
            Aeroplane("AAA", "Spain", 100, -500)

    def test_bool_is_not_number(self):
        with pytest.raises(TypeError):
            Aeroplane("AAA", "Spain", True, 500)

    def test_equality_by_velocity(self):
        first = Aeroplane("AAA", "Spain", 100, 500)
        second = Aeroplane("BBB", "France", 100, 900)
        assert first == second
        assert first != "не самолёт"

    def test_less_than_by_velocity(self):
        slow = Aeroplane("AAA", "Spain", 100, 500)
        fast = Aeroplane("BBB", "France", 300, 500)
        assert slow < fast
        assert fast > slow
        assert sorted([fast, slow]) == [slow, fast]

    def test_is_higher_and_lower(self):
        high = Aeroplane("AAA", "Spain", 100, 9000)
        low = Aeroplane("BBB", "France", 100, 500)
        assert high.is_higher_than(low)
        assert low.is_lower_than(high)
        assert not high.is_lower_than(low)

    def test_cast_to_object_list(self):
        states = [
            make_state(),
            make_state(callsign="TEST02", altitude=5000.0, velocity=250.0),
        ]
        aeroplanes = Aeroplane.cast_to_object_list(states)
        assert len(aeroplanes) == 2
        assert aeroplanes[0].callsign == "TEST01"
        assert aeroplanes[1].baro_altitude == 5000.0

    def test_cast_skips_broken_rows(self):
        states = [
            make_state(),
            ["x", "", "Spain", None, None, None, None, 100, False, 1],
            ["x", "CALL", "Spain", None, None, None, None, "нет", False, 1],
            ["короткая", "строка"],
        ]
        aeroplanes = Aeroplane.cast_to_object_list(states)
        assert len(aeroplanes) == 1
        assert aeroplanes[0].callsign == "TEST01"

    def test_cast_handles_none_callsign(self):
        state = make_state(callsign=None)
        assert Aeroplane.cast_to_object_list(state) == []

    def test_to_dict(self, aeroplane):
        data = aeroplane.to_dict()
        assert data == {
            "callsign": "UAL1621",
            "origin_country": "United States",
            "velocity": 268.79,
            "baro_altitude": 10203.18,
            "on_ground": False,
        }

    def test_str_is_readable(self, aeroplane):
        text = str(aeroplane)
        assert "UAL1621" in text
        assert "в воздухе" in text
