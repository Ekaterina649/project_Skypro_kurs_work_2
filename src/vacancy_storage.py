import csv
import json
import os
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from src.converters import dict_to_vacancy, vacancy_to_dict
from src.vacancies import Vacancy


class AbstractVacancyStorage(ABC):
    """Абстрактный класс для работы с файлами вакансий"""

    @abstractmethod
    def get_data_from_file(self, criteria: Optional[Dict[str, Any]] = None) -> List[Vacancy]:
        """Получение вакансий из хранилища"""
        pass

    @abstractmethod
    def add_data_to_file(self, vacancies: List[Vacancy]) -> None:
        """Добавление вакансий в хранилище"""
        pass

    @abstractmethod
    def del_data_from_file(self, criteria: Dict[str, Any]) -> None:
        """Удаление вакансий по критериям"""
        pass


class JSONVacancyStorage(AbstractVacancyStorage):
    """Класс для работы с JSON-файлами вакансий"""

    def __init__(self, filename: str = "vacancies.json") -> None:
        self._filename = filename
        self._ensure_file_exists()

    def _ensure_file_exists(self) -> None:
        if not os.path.exists(self._filename):
            with open(self._filename, "w", encoding="utf-8") as f:
                json.dump([], f)

    def _read_vacancies(self) -> List[Dict[str, Any]]:
        try:
            with open(self._filename, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return [dict(item) for item in data]
                return []
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def _write_vacancies(self, vacancies: List[Dict[str, Any]]) -> None:
        with open(self._filename, "w", encoding="utf-8") as f:
            json.dump(vacancies, f, indent=2, ensure_ascii=False)

    def _is_duplicate(self, existing_vacancies: List[Dict[str, Any]], new_vacancy: Dict[str, Any]) -> bool:
        for vacancy in existing_vacancies:
            if vacancy.get("url") == new_vacancy.get("url") and vacancy.get("title") == new_vacancy.get("title"):
                return True
        return False

    def add_data_to_file(self, vacancies: List[Vacancy]) -> None:
        existing_vacancies = self._read_vacancies()
        for v in vacancies:
            vacancy_dict = vacancy_to_dict(v)
            if not self._is_duplicate(existing_vacancies, vacancy_dict):
                existing_vacancies.append(vacancy_dict)
        self._write_vacancies(existing_vacancies)

    def get_data_from_file(self, criteria: Optional[Dict[str, Any]] = None) -> List[Vacancy]:
        if criteria is None:
            criteria = {}

        received_vacancies = self._read_vacancies()
        filtered_vacancies: List[Vacancy] = []

        for vacancy in received_vacancies:
            match = True
            for key, value in criteria.items():
                if key == "min_salary" and vacancy.get("salary", 0) < value:
                    match = False
                    break
                elif key == "max_salary" and vacancy.get("salary", 0) > value:
                    match = False
                    break
                elif key == "keyword":
                    if value.lower() not in vacancy.get("title", "").lower() and \
                       value.lower() not in vacancy.get("description", "").lower():
                        match = False
                        break
                elif vacancy.get(key) != value:
                    match = False
                    break
            if match:
                filtered_vacancies.append(dict_to_vacancy(vacancy))

        return filtered_vacancies

    def del_data_from_file(self, criteria: Dict[str, Any]) -> None:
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
        if not os.path.exists(self._filename):
            with open(self._filename, mode="w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(
                    f, fieldnames=["title", "salary", "url", "description", "employer_name", "area_name", "experience"]
                )
                writer.writeheader()

    def _read_vacancies(self) -> List[Dict[str, Any]]:
        try:
            with open(self._filename, mode="r", encoding="utf-8", newline="") as f:
                reader = csv.DictReader(f)
                return [dict(row) for row in reader]
        except FileNotFoundError:
            return []

    def _write_vacancies(self, vacancies: List[Dict[str, Any]]) -> None:
        with open(self._filename, mode="w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(
                f, fieldnames=["title", "salary", "url", "description", "employer_name", "area_name", "experience"]
            )
            writer.writeheader()
            writer.writerows(vacancies)

    def _is_duplicate(self, existing_vacancies: List[Dict[str, Any]], new_vacancy: Dict[str, Any]) -> bool:
        for vacancy in existing_vacancies:
            if vacancy.get("url") == new_vacancy.get("url") and vacancy.get("title") == new_vacancy.get("title"):
                return True
        return False

    def add_data_to_file(self, vacancies: List[Vacancy]) -> None:
        existing_vacancies = self._read_vacancies()
        for v in vacancies:
            vacancy_dict = vacancy_to_dict(v)
            vacancy_dict["salary"] = str(vacancy_dict["salary"])
            if not self._is_duplicate(existing_vacancies, vacancy_dict):
                existing_vacancies.append(vacancy_dict)
        self._write_vacancies(existing_vacancies)

    def get_data_from_file(self, criteria: Optional[Dict[str, Any]] = None) -> List[Vacancy]:
        if criteria is None:
            criteria = {}

        received_vacancies = self._read_vacancies()
        filtered_vacancies: List[Vacancy] = []

        for vacancy in received_vacancies:
            try:
                vacancy["salary"] = int(vacancy.get("salary", 0))
            except (ValueError, TypeError):
                vacancy["salary"] = 0
            match = True
            for key, value in criteria.items():
                if key == "min_salary" and vacancy.get("salary", 0) < value:
                    match = False
                    break
                elif key == "max_salary" and vacancy.get("salary", 0) > value:
                    match = False
                    break
                elif key == "keyword":
                    if value.lower() not in vacancy.get("title", "").lower() and \
                       value.lower() not in vacancy.get("description", "").lower():
                        match = False
                        break
                elif vacancy.get(key) != value:
                    match = False
                    break
            if match:
                filtered_vacancies.append(dict_to_vacancy(vacancy))

        return filtered_vacancies

    def del_data_from_file(self, criteria: Dict[str, Any]) -> None:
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
