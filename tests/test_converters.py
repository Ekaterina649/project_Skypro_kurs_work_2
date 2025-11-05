from src.converters import dict_to_vacancy, vacancy_to_dict
from src.vacancies import Vacancy


def test_vacancy_to_dict() -> None:
    """Тест преобразования Vacancy в словарь"""
    vacancy = Vacancy(
        title="Python Developer",
        salary=150000,
        url="https://hh.ru/vacancy/1",
        description="Разработка на Python",
        employer_name="Компания X",
        area_name="Москва",
        experience="Опыт работы от 3 лет",
        query="Python",
    )

    expected = {
        "title": "Python Developer",
        "salary": 150000,
        "url": "https://hh.ru/vacancy/1",
        "description": "Разработка на Python",
        "employer_name": "Компания X",
        "area_name": "Москва",
        "experience": "Опыт работы от 3 лет",
        "query": "Python",
    }

    assert vacancy_to_dict(vacancy) == expected


def test_dict_to_vacancy() -> None:
    """Тест преобразования словаря в Vacancy"""
    data = {
        "title": "Python Developer",
        "salary": 150000,
        "url": "https://hh.ru/vacancy/1",
        "description": "Разработка на Python",
        "employer_name": "Компания X",
        "area_name": "Москва",
        "experience": "Опыт работы от 3 лет",
        "query": "Python",
    }

    vacancy = dict_to_vacancy(data)
    assert isinstance(vacancy, Vacancy)
    assert vacancy.title == "Python Developer"
    assert vacancy.salary == 150000
    assert vacancy.url == "https://hh.ru/vacancy/1"
    assert vacancy.description == "Разработка на Python"
    assert vacancy.employer_name == "Компания X"
    assert vacancy.area_name == "Москва"
    assert vacancy.experience == "Опыт работы от 3 лет"
    assert vacancy.query == "Python"


def test_dict_to_vacancy_with_missing_fields() -> None:
    """Тест преобразования словаря с отсутствующими полями"""
    incomplete_data: dict = {}
    vacancy = dict_to_vacancy(incomplete_data)
    assert vacancy.title == "Не указано"
    assert vacancy.salary == 0
    assert vacancy.url == "Не указан"
    assert vacancy.description == "Описание отсутствует"
    assert vacancy.employer_name == "Не указан"
    assert vacancy.area_name == "Не указано"
    assert vacancy.experience == "Не указан"
    assert vacancy.query == ""