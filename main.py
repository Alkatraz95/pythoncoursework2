"""Точка входа курсовой работы: взаимодействие с пользователем."""
from src.aeroplane import Aeroplane
from src.api import AeroplanesAPI
from src.json_saver import JSONSaver


def filter_aeroplanes(aeroplanes: list, filter_words: list[str]) -> list:
    """Оставляет самолёты, чья страна регистрации содержит любое слово."""
    if not filter_words:
        return aeroplanes
    words = [word.strip().lower() for word in filter_words if word.strip()]
    if not words:
        raise ValueError("Список стран для фильтрации пуст")
    return [
        aeroplane for aeroplane in aeroplanes
        if any(word in aeroplane.origin_country.lower() for word in words)
    ]


def get_aeroplanes_by_altitude(aeroplanes: list, altitude_range: str) -> list:
    """Отбирает самолёты, чья высота попадает в диапазон."""
    if not altitude_range.strip():
        return aeroplanes
    try:
        min_text, max_text = [
            part.strip() for part in altitude_range.split("-", 1)
        ]
        min_alt = float(min_text) if min_text else 0.0
        max_alt = float(max_text) if max_text else float("inf")
    except ValueError as error:
        raise ValueError(
            "Диапазон высот указан неверно. Пример: 500 - 1500"
        ) from error
    if min_alt > max_alt:
        raise ValueError("Минимум высоты не может быть больше максимума")
    return [
        aeroplane for aeroplane in aeroplanes
        if min_alt <= aeroplane.baro_altitude <= max_alt
    ]


def sort_aeroplanes(aeroplanes: list) -> list:
    """Сортирует самолёты по высоте по убыванию."""
    return sorted(aeroplanes, key=lambda a: a.baro_altitude, reverse=True)


def get_top_aeroplanes(aeroplanes: list, top_n: int) -> list:
    """Возвращает первые N самолётов списка."""
    return aeroplanes[:top_n]


def print_aeroplanes(aeroplanes: list) -> None:
    """Печатает самолёты в человекочитаемом виде."""
    if not aeroplanes:
        print("Самолётов по заданным критериям не найдено")
        return
    for number, aeroplane in enumerate(aeroplanes, start=1):
        print(f"{number}. {aeroplane}")


def user_interaction() -> None:
    """Взаимодействие с пользователем через консоль."""
    try:
        country = input("Введите название страны: ").strip()
        if not country:
            raise ValueError("Название страны не может быть пустым")

        api = AeroplanesAPI()
        states = api.get_aeroplanes(country)
        if not states:
            print("Не удалось получить данные о самолётах")
            return

        aeroplanes = Aeroplane.cast_to_object_list(states)
        if not aeroplanes:
            print("В воздушном пространстве страны сейчас нет самолётов")
            return

        json_saver = JSONSaver()
        for aeroplane in aeroplanes:
            json_saver.add_data(aeroplane)
        print(f"Сохранено самолётов: {len(aeroplanes)}")

        top_n_text = input("Введите количество самолётов для вывода в топ N: ")
        top_n = int(top_n_text)
        if top_n <= 0:
            raise ValueError("N должно быть положительным числом")

        filter_words = input(
            "Введите названия стран для фильтрации по стране регистрации: "
        ).split()

        altitude_range = input(
            "Введите диапазон высот полета (пример: 500 - 1500): "
        )

        filtered_aeroplanes = filter_aeroplanes(aeroplanes, filter_words)
        ranged_aeroplanes = get_aeroplanes_by_altitude(
            filtered_aeroplanes, altitude_range
        )
        sorted_aeroplanes = sort_aeroplanes(ranged_aeroplanes)
        top_aeroplanes = get_top_aeroplanes(sorted_aeroplanes, top_n)
        print_aeroplanes(top_aeroplanes)
    except ValueError as error:
        print(f"Ошибка ввода: {error}")
    except KeyboardInterrupt:
        print("\nПрограмма остановлена пользователем")


if __name__ == "__main__":
    user_interaction()
