import json
from unittest.mock import mock_open, patch, MagicMock
from pathlib import Path

from src.converters import vacancy_to_dict
from src.vacancies import Vacancy
from src.vacancy_storage import CSVVacancyStorage, JSONVacancyStorage

sample_vacancy = Vacancy(
    title="Python Developer",
    salary=150000,
    url="https://hh.ru/vacancy/1",
    description="Разработка на Python",
    employer_name="Компания X",
    area_name="Москва",
    experience="Опыт работы от 3 лет",
    query="Python",
)

sample_vacancy_dict = vacancy_to_dict(sample_vacancy)


@patch("builtins.open", new_callable=mock_open, read_data="[]")
def test_json_add_data(mock_file: MagicMock) -> None:
    """Тест добавления данных в JSON хранилище"""
    storage = JSONVacancyStorage(filename="test.json")
    storage.add_data_to_file([sample_vacancy])

    assert mock_file.called
    handle = mock_file()
    handle.write.assert_called()


@patch("builtins.open", new_callable=mock_open, read_data=json.dumps([sample_vacancy_dict]))
def test_json_get_data(mock_file: MagicMock) -> None:
    """Тест получения данных из JSON хранилища"""
    storage = JSONVacancyStorage(filename="test.json")
    results = storage.get_data_from_file({"query": "Python"})

    assert len(results) == 1
    assert results[0].title == "Python Developer"


@patch("builtins.open", new_callable=mock_open, read_data=json.dumps([sample_vacancy_dict]))
def test_json_del_data(mock_file: MagicMock) -> None:
    """Тест удаления данных из JSON хранилища"""
    storage = JSONVacancyStorage(filename="test.json")
    storage.del_data_from_file({"title": "Python Developer"})

    handle = mock_file()
    handle.write.assert_called()


csv_content = "title,salary,url,description,employer_name,area_name,experience\nPython Developer,150000,https://hh.ru/vacancy/1,Разработка на Python,Компания X,Москва,Опыт работы от 3 лет\n"


@patch("builtins.open", new_callable=mock_open, read_data=csv_content)
def test_csv_add_data(mock_file: MagicMock) -> None:
    """Тест добавления данных в CSV хранилище"""
    storage = CSVVacancyStorage(filename="test.csv")
    storage.add_data_to_file([sample_vacancy])

    handle = mock_file()
    handle.write.assert_called()


@patch("builtins.open", new_callable=mock_open, read_data=csv_content)
def test_csv_get_data(mock_file: MagicMock) -> None:
    """Тест получения данных из CSV хранилища"""
    storage = CSVVacancyStorage(filename="test.csv")
    results = storage.get_data_from_file({"title": "Python Developer"})

    assert len(results) == 1
    assert results[0].salary == 150000
    assert results[0].title == "Python Developer"


@patch("builtins.open", new_callable=mock_open, read_data=csv_content)
def test_csv_del_data(mock_file: MagicMock) -> None:
    """Тест удаления данных из CSV хранилища"""
    storage = CSVVacancyStorage(filename="test.csv")
    storage.del_data_from_file({"title": "Python Developer"})

    handle = mock_file()
    handle.write.assert_called()