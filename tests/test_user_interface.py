from unittest.mock import MagicMock, patch
from typing import Dict, Any, List

from src.user_interface import fetch_and_save_vacancies, main_menu
from src.vacancies import Vacancy


def test_fetch_and_save_vacancies() -> None:
    """Тест функции получения и сохранения вакансий"""
    fake_api = MagicMock()
    fake_storage = MagicMock()
    last_query_holder: Dict[str, Any] = {"last_query": None}

    fake_api.get_vacancies.return_value = [
        {
            "name": "Python Developer",
            "salary": {"from": 150000},
            "alternate_url": "https://hh.ru/vacancy/1",
            "snippet": {"responsibility": "Разработка на Python"},
            "employer": {"name": "Компания X"},
            "area": {"name": "Москва"},
            "experience": {"name": "Опыт работы от 3 лет"},
        }
    ]

    with patch("builtins.input", return_value="Python"):
        with patch("builtins.print") as mock_print:
            fetch_and_save_vacancies(fake_api, fake_storage, last_query_holder)

    # Проверяем, что API вызван с правильным параметром
    fake_api.get_vacancies.assert_called_once_with("Python")

    # Проверяем, что storage.add_data_to_file вызван с объектом Vacancy
    args, _ = fake_storage.add_data_to_file.call_args
    vacancies_list: List[Vacancy] = args[0]
    assert isinstance(vacancies_list[0], Vacancy)
    assert vacancies_list[0].title == "Python Developer"

    assert last_query_holder["last_query"] == "Python"
    mock_print.assert_called()


def test_main_menu_exit() -> None:
    """Тест выхода из главного меню"""
    # Мокаем API, Storage, input и print
    fake_api = MagicMock()
    fake_storage = MagicMock()

    fake_api.get_vacancies.return_value = []
    inputs = iter(["Python", "0"])  # Сначала запрос, потом выход

    with patch("builtins.input", lambda _: next(inputs)):
        with patch("builtins.print") as mock_print:
            with patch("src.user_interface.HHServiceApi", return_value=fake_api):
                with patch("src.user_interface.JSONVacancyStorage", return_value=fake_storage):
                    main_menu()

    # Проверяем, что print с текстом выхода был вызван
    mock_print.assert_any_call("Вы вышли из программы")