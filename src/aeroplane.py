"""Модуль с классом самолёта."""
from __future__ import annotations

from functools import total_ordering


@total_ordering
class Aeroplane:
    """Информация о самолёте из ответа OpenSky Network.

    Естественный порядок сравнения — по скорости.
    Сравнение по высоте — через отдельные методы.
    """

    def __init__(
        self,
        callsign: str,
        origin_country: str,
        velocity: float,
        baro_altitude: float,
        on_ground: bool = False,
    ) -> None:
        self.callsign = callsign
        self.origin_country = origin_country
        self.velocity = velocity
        self.baro_altitude = baro_altitude
        self.on_ground = on_ground

    # --- инкапсуляция и валидация ---

    @property
    def callsign(self) -> str:
        return self._callsign

    @callsign.setter
    def callsign(self, value: str) -> None:
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Позывной должен быть непустой строкой")
        self._callsign = value.strip()

    @property
    def origin_country(self) -> str:
        return self._origin_country

    @origin_country.setter
    def origin_country(self, value: str) -> None:
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Страна регистрации должна быть непустой строкой")
        self._origin_country = value.strip()

    @property
    def velocity(self) -> float:
        return self._velocity

    @velocity.setter
    def velocity(self, value: float) -> None:
        self._velocity = self._validate_number(value, "Скорость")

    @property
    def baro_altitude(self) -> float:
        return self._baro_altitude

    @baro_altitude.setter
    def baro_altitude(self, value: float) -> None:
        self._baro_altitude = self._validate_number(value, "Высота")

    @staticmethod
    def _validate_number(value, name: str) -> float:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} должна быть числом")
        if value < 0:
            raise ValueError(f"{name} не может быть отрицательной")
        return float(value)

    # --- сравнение по скорости (естественный порядок) ---

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self.velocity == other.velocity

    def __lt__(self, other: "Aeroplane") -> bool:
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self.velocity < other.velocity

    # --- сравнение по высоте ---

    def is_higher_than(self, other: "Aeroplane") -> bool:
        return self.baro_altitude > other.baro_altitude

    def is_lower_than(self, other: "Aeroplane") -> bool:
        return self.baro_altitude < other.baro_altitude

    # --- преобразование ответа API в объекты ---

    @classmethod
    def cast_to_object_list(cls, states: list) -> list["Aeroplane"]:
        """Создаёт список Aeroplane из ответа OpenSky.

        Строки с некорректными данными пропускаются.
        """
        aeroplanes = []
        for state in states:
            try:
                aeroplanes.append(
                    cls(
                        callsign=(state[1] or "").strip(),
                        origin_country=state[2],
                        velocity=state[9],
                        baro_altitude=state[7],
                        on_ground=state[8],
                    )
                )
            except (ValueError, TypeError, IndexError):
                continue
        return aeroplanes

    def to_dict(self) -> dict:
        """Возвращает словарь с данными самолёта для сохранения в файл."""
        return {
            "callsign": self.callsign,
            "origin_country": self.origin_country,
            "velocity": self.velocity,
            "baro_altitude": self.baro_altitude,
            "on_ground": self.on_ground,
        }

    def __str__(self) -> str:
        status = "на земле" if self.on_ground else "в воздухе"
        return (
            f"{self.callsign or '(без позывного)'} ({self.origin_country}): "
            f"скорость {self.velocity:.1f} м/с, высота "
            f"{self.baro_altitude:.0f} м, {status}"
        )
