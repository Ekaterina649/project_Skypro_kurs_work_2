import csv
import json
import os
from abc import ABC, abstractmethod
from typing import Dict, Any, List

from src.converters import vacancy_to_dict, dict_to_vacancy
from src.vacancies import Vacancy


class AbstractVacancyStorage(ABC):
    """Абстрактный класс для работы с файлами"""

    @abstractmethod
    def get_data_from_file(self, criteria: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Класс для получения данных из файла"""
        pass

    @abstractmethod
    def add_data_to_file(self, vacancies: List[Dict[str, Any]] ) -> None:
        """Метод для получения добавления данных в файл"""
        pass

    @abstractmethod
    def del_data_from_file(self, criteria: Dict[str, Any]) -> None:
        """Метод для удаления данных из файла"""
        pass

class JSONVacancyStorage(AbstractVacancyStorage):
    """Класс для работы с JSON-файлами вакансий"""

    def __init__(self, filename: str = "vacancies.json") -> None:
        self._filename = filename
        self._ensure_file_exists()

    def _ensure_file_exists(self) -> None:
        """Создает файл если он не существует"""
        if not os.path.exists(self._filename):
            with open(self._filename, 'w', encoding='utf-8') as f:
                json.dump([], f)

    @property
    def filename(self) -> str:
        return self._filename

    def _read_vacancies(self) -> List[Dict[str, Any]]:
        """Читает все вакансии из файла"""
        try:
            with open(self._filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            return []

    def _write_vacancies(self, vacancies: List[Dict[str, Any]]) -> None:
        """Записывает вакансии в файл"""
        with open(self._filename, 'w', encoding='utf-8') as f:
            json.dump(vacancies, f, indent=2, ensure_ascii=False)

    def _is_duplicate(self, existing_vacancies: List[Dict[str, Any]], new_vacancy: Dict[str, Any]) -> bool:
        """Проверяет, является ли вакансия дубликатом"""
        for vacancy in existing_vacancies:
            if (vacancy.get('url') == new_vacancy.get('url') and
                    vacancy.get('title') == new_vacancy.get('title')):
                return True
        return False


    def add_data_to_file(self, vacancies: List["Vacancy"]) -> None:
        """Добавляет вакансии в файл, избегая дубликатов"""
        existing_vacancies = self._read_vacancies()
        for v in vacancies:
            vacancy_dict = vacancy_to_dict(v)
            if not self._is_duplicate(existing_vacancies, vacancy_dict):
                existing_vacancies.append(vacancy_dict)
        self._write_vacancies(existing_vacancies)

    def get_data_from_file(self, criteria: Dict[str, Any] = None) -> List["Vacancy"]:
        """Получает вакансии из JSON и возвращает список объектов Vacancy"""
        if criteria is None:
            criteria = {}

        received_vacancies = self._read_vacancies()
        filtered_vacancies = []

        for vacancy in received_vacancies:
            match = True
            for key, value in criteria.items():
                if key == "min_salary":
                    if vacancy.get('salary', 0) < value:
                        match = False
                        break
                elif key == "max_salary":
                    if vacancy.get('salary', 0) > value:
                        match = False
                        break
                elif key == 'keyword':
                    if (value.lower() not in vacancy.get('title', '').lower() and
                            value.lower() not in vacancy.get('description', '').lower()):
                        match = False
                        break
                elif vacancy.get(key) != value:
                    match = False
                    break

            if match:
                filtered_vacancies.append(dict_to_vacancy(vacancy))

        return filtered_vacancies

    def del_data_from_file(self, criteria: Dict[str, Any]) -> None:
        """Удаляет вакансии из JSON-файла по критериям"""
        vacancies = self._read_vacancies()
        vacancies_to_keep = []

        for vacancy in vacancies:
            match = True
            for key, value in criteria.items():
                if vacancy.get(key) == value:
                    match = False
                    break
            if match:
                vacancies_to_keep.append(vacancy)

        self._write_vacancies(vacancies_to_keep)



class CSVVacancyStorage(AbstractVacancyStorage):
    """Класс для работы с CSV-файлами вакансий"""

    def __init__(self, filename: str = "vacancies.csv") -> None:
        self._filename = filename
        self._ensure_file_exists()

    def _ensure_file_exists(self) -> None:
        """Создает файл если он не существует"""
        if not os.path.exists(self._filename):
            with open(self._filename, mode='w', encoding='utf-8',newline="") as f:
                writer = csv.DictWriter(f,fieldnames=[
                        "title", "salary", "url", "description",
                        "employer_name", "area_name", "experience"
                    ])
                writer.writeheader()


    def _read_vacancies(self) -> List[Dict[str, Any]]:
        """Читает все вакансии из файла"""
        try:
            with open(self._filename, mode='r', encoding='utf-8',newline="") as f:
                reader = csv.DictReader(f)
                return [dict(row) for row in reader]
        except FileNotFoundError:
            return []

    def _write_vacancies(self, vacancies: List[Dict[str, Any]]) -> None:
        """Перезаписывает CSV новым списком вакансий"""
        with open(self._filename, mode="w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=[
                    "title", "salary", "url", "description",
                    "employer_name", "area_name", "experience"
                ]
            )
            writer.writeheader()
            writer.writerows(vacancies)

    def _is_duplicate(self, existing_vacancies: List[Dict[str, Any]], new_vacancy: Dict[str, Any]) -> bool:
        """Проверяет, является ли вакансия дубликатом"""
        for vacancy in existing_vacancies:
            if (vacancy.get('url') == new_vacancy.get('url') and
                    vacancy.get('title') == new_vacancy.get('title')):
                return True
        return False

    def add_data_to_file(self, vacancies: List["Vacancy"]) -> None:
        """Добавляет вакансии в файл, избегая дубликатов"""
        existing_vacancies = self._read_vacancies()
        for v in vacancies:
            vacancy_dict = vacancy_to_dict(v)
            vacancy_dict["salary"] = str(vacancy_dict["salary"])
            if not self._is_duplicate(existing_vacancies, vacancy_dict):
                existing_vacancies.append(vacancy_dict)
        self._write_vacancies(existing_vacancies)

    def get_data_from_file(self, criteria: Dict[str, Any] = None) -> List["Vacancy"]:
        """Возвращает список объектов Vacancy из CSV"""
        if criteria is None:
            criteria = {}

        received_vacancies = self._read_vacancies()
        filtered_vacancies = []

        for vacancy in received_vacancies:
            try:
                vacancy["salary"] = int(vacancy.get("salary", 0))
            except (ValueError, TypeError):
                vacancy["salary"] = 0
            match = True
            for key, value in criteria.items():
                if key == "min_salary":
                    if vacancy.get('salary', 0) < value:
                        match = False
                        break
                elif key == "max_salary":
                    if vacancy.get('salary', 0) > value:
                        match = False
                        break
                elif key == 'keyword':
                    if (value.lower() not in vacancy.get('title', '').lower() and
                            value.lower() not in vacancy.get('description', '').lower()):
                        match = False
                        break
                elif vacancy.get(key) != value:
                    match = False
                    break

            if match:
                filtered_vacancies.append(dict_to_vacancy(vacancy))

        return filtered_vacancies

    def del_data_from_file(self, criteria: Dict[str, Any]) -> None:
        """Удаляет вакансии из JSON-файла по критериям"""
        vacancies = self._read_vacancies()
        vacancies_to_keep = []

        for vacancy in vacancies:
            match = True
            for key, value in criteria.items():
                if vacancy.get(key) == value:
                    match = False
                    break
            if match:
                vacancies_to_keep.append(vacancy)

        self._write_vacancies(vacancies_to_keep)









