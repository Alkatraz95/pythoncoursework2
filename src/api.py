"""Модуль для работы с внешними API: Nominatim и OpenSky Network."""
from abc import ABC, abstractmethod

import requests


class APIConnector(ABC):
    """Абстрактный класс для подключения к внешним API."""

    @abstractmethod
    def _connect(self, url: str, params: dict | None = None):
        """Отправляет запрос к сервису и возвращает объект Response."""

    @abstractmethod
    def get_aeroplanes(self, country: str) -> list:
        """Возвращает данные от внешнего сервиса по стране."""


class AeroplanesAPI(APIConnector):
    """Получение информации о самолётах в воздушном пространстве страны.

    Координаты страны берутся с API nominatim.openstreetmap.org,
    самолёты в её воздушном пространстве — с API opensky-network.org.
    """

    NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
    OPENSKY_URL = "https://opensky-network.org/api/states/all"

    def __init__(self) -> None:
        self._session = requests.Session()
        self._session.headers.update(
            {"User-Agent": "AeroplanesCoursework/1.0"}
        )

    def _connect(self, url: str, params: dict | None = None):
        """Отправляет GET-запрос и обрабатывает сетевые ошибки."""
        try:
            response = self._session.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response
        except requests.exceptions.RequestException as error:
            print(f"Ошибка запроса к {url}: {error}")
            return None

    def get_country_coordinates(self, country: str) -> list | None:
        """Возвращает boundingbox страны: юг, север, запад, восток."""
        response = self._connect(
            self.NOMINATIM_URL,
            params={"country": country, "format": "json", "limit": 1},
        )
        if response is None:
            return None
        try:
            data = response.json()
            boundingbox = data[0]["boundingbox"]
            return [float(value) for value in boundingbox]
        except (ValueError, KeyError, IndexError) as error:
            print(f"Не удалось получить координаты страны: {error}")
            return None

    def get_aeroplanes(self, country: str) -> list:
        """Возвращает список самолётов в воздушном пространстве страны."""
        boundingbox = self.get_country_coordinates(country)
        if boundingbox is None:
            return []
        south, north, west, east = boundingbox
        response = self._connect(
            self.OPENSKY_URL,
            params={
                "lamin": south, "lamax": north,
                "lomin": west, "lomax": east,
            },
        )
        if response is None:
            return []
        try:
            states = response.json().get("states") or []
            return states
        except ValueError as error:
            print(f"Не удалось разобрать ответ OpenSky: {error}")
            return []
