"""Модуль для сохранения и получения информации о самолётах."""
from __future__ import annotations

import json
import os
from abc import ABC, abstractmethod

from src.aeroplane import Aeroplane


class FileSaver(ABC):
    """Абстрактное хранилище информации о самолётах."""

    @abstractmethod
    def add_data(self, aeroplane: Aeroplane) -> None:
        """Добавляет информацию о самолёте в хранилище."""

    @abstractmethod
    def get_data(self, **filters) -> list[dict]:
        """Возвращает данные из хранилища по указанным критериям."""

    @abstractmethod
    def delete_data(self, callsign: str) -> bool:
        """Удаляет информацию о самолёте по позывному."""


class JSONSaver(FileSaver):
    """Хранение информации о самолётах в JSON-файле."""

    def __init__(self, filename: str = "aeroplanes.json") -> None:
        self._filename = filename
        self._ensure_file()

    def _ensure_file(self) -> None:
        """Создаёт файл хранилища с пустым списком, если его нет."""
        if not os.path.exists(self._filename):
            try:
                with open(self._filename, "w", encoding="utf-8") as file:
                    json.dump([], file)
            except OSError as error:
                print(f"Не удалось создать файл хранилища: {error}")

    def _read_file(self) -> list:
        """Читает данные из файла, при ошибке возвращает пустой список."""
        try:
            with open(self._filename, "r", encoding="utf-8") as file:
                data = json.load(file)
            return data if isinstance(data, list) else []
        except (OSError, ValueError) as error:
            print(f"Не удалось прочитать файл хранилища: {error}")
            return []

    def _write_file(self, data: list) -> None:
        """Записывает данные в файл."""
        try:
            with open(self._filename, "w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=4)
        except OSError as error:
            print(f"Не удалось сохранить данные в файл: {error}")

    def add_data(self, aeroplane: Aeroplane) -> None:
        """Добавляет самолёт в хранилище."""
        if not isinstance(aeroplane, Aeroplane):
            print("Можно добавлять только объекты Aeroplane")
            return
        data = self._read_file()
        data.append(aeroplane.to_dict())
        self._write_file(data)

    def get_data(self, **filters) -> list[dict]:
        """Возвращает данные из хранилища по критериям (например, country)."""
        data = self._read_file()
        country = filters.get("country")
        if country:
            country = country.lower()
            data = [
                item for item in data
                if item.get("origin_country", "").lower() == country
            ]
        return data

    def delete_data(self, callsign: str) -> bool:
        """Удаляет самолёт по позывному, возвращает признак успеха."""
        data = self._read_file()
        filtered = [
            item for item in data
            if item.get("callsign") != callsign
        ]
        if len(filtered) == len(data):
            print(f"Самолёт с позывным {callsign} не найден")
            return False
        self._write_file(filtered)
        return True

    # --- заглушки под будущую интеграцию с БД ---

    def connect_to_database(self) -> None:
        """Заглушка: будет реализована при интеграции с базой данных."""
        raise NotImplementedError("Интеграция с БД пока не реализована")

    def create_table(self) -> None:
        """Заглушка: будет реализована при интеграции с базой данных."""
        raise NotImplementedError("Интеграция с БД пока не реализована")
