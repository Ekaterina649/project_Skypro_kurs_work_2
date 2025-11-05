import csv
import json
import logging
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.config import DATA_DIR, LOGS_DIR
from src.converters import dict_to_vacancy, vacancy_to_dict
from src.vacancies import Vacancy

logger = logging.getLogger("vacancy_storage")
logger.setLevel(logging.DEBUG)
file_handler = logging.FileHandler(LOGS_DIR / "vacancy_storage.log", encoding="utf-8", mode="w")
file_formatter = logging.Formatter("%(asctime)s - %(module)s - %(levelname)s - %(message)s")
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)


class AbstractVacancyStorage(ABC):
    """
    Абстрактный базовый класс для реализации различных  вакансий.
    """

    @property
    @abstractmethod
    def name_filename(self) -> Path:
        """
        Абстрактное свойство для получения пути к файлу хранилища.
        """
        ...

    @abstractmethod
    def get_data_from_file(self, criteria: Optional[Dict[str, Any]] = None) -> List[Vacancy]:
        """
        Абстрактный метод для получения вакансий из хранилища с возможностью фильтрации.
        """
        pass

    @abstractmethod
    def add_data_to_file(self, vacancies: List[Vacancy]) -> None:
        """
        Абстрактный метод для добавления вакансий
        """
        pass

    @abstractmethod
    def del_data_from_file(self, criteria: Dict[str, Any]) -> None:
        """
        Абстрактный метод для удаления вакансий по критериям.
        """
        pass


class JSONVacancyStorage(AbstractVacancyStorage):
    """
    Класс для работы с хранилищем вакансий в формате JSON.
    """

    def __init__(self, filename: str = "vacancies.json") -> None:
        """
        Инициализация JSON хранилища вакансий.
        """
        self._filename: Path = DATA_DIR / filename
        self._ensure_file_exists()
        logger.debug(f"Инициализирован JSONVacancyStorage с файлом {self._filename}")

    @property
    def name_filename(self) -> Path:
        """
        Получение пути к JSON-файлу
        """
        return self._filename

    def _ensure_file_exists(self) -> None:
        """
        Метод для создания файла хранилища, если он не существует.
        """
        if not self._filename.exists():
            with open(self._filename, "w", encoding="utf-8") as f:
                json.dump([], f)
            logger.info(f"Создан новый JSON-файл: {self._filename}")

    def _read_vacancies(self) -> List[Dict[str, Any]]:
        """
        Метод для чтения вакансий из JSON-файла.
        """
        try:
            with open(self._filename, "r", encoding="utf-8") as f:
                data = json.load(f)
                if not isinstance(data, list):
                    return []
                return data
        except (FileNotFoundError, json.JSONDecodeError):
            logger.error(f"Ошибка чтения JSON-файла {self._filename}")
            return []

    def _write_vacancies(self, vacancies: List[Dict[str, Any]]) -> None:
        """
        Метод для записи вакансий в JSON-файл.
        """
        with open(self._filename, "w", encoding="utf-8") as f:
            json.dump(vacancies, f, indent=2, ensure_ascii=False)

    def _is_duplicate(self, existing: List[Dict[str, Any]], new: Dict[str, Any]) -> bool:
        """
        Метод для проверки дубликатов вакансий.
        """
        return any(
            vacancy.get("url") == new.get("url") and vacancy.get("title") == new.get("title") for vacancy in existing
        )

    def add_data_to_file(self, vacancies: List[Vacancy]) -> None:
        """
        Добавление вакансий в JSON-файл с проверкой на дубликаты.
        """
        existing = self._read_vacancies()
        added_count = 0
        for v in vacancies:
            vacancy_dict = vacancy_to_dict(v)
            vacancy_dict["query"] = getattr(v, "_query", None)
            if not self._is_duplicate(existing, vacancy_dict):
                existing.append(vacancy_dict)
                added_count += 1
        self._write_vacancies(existing)
        logger.info(f"Добавлено {added_count} новых вакансий (всего: {len(existing)})")

    def get_data_from_file(self, criteria: Optional[Dict[str, Any]] = None) -> List[Vacancy]:
        """
        Получение вакансий из JSON-файла с фильтрацией по критериям.
        """
        if criteria is None:
            criteria = {}
        all_vacancies = self._read_vacancies()
        filtered: List[Vacancy] = []

        for v in all_vacancies:
            match = True
            for key, value in criteria.items():
                text = (v.get("title", "") + " " + v.get("description", "")).lower()
                if key == "min_salary" and v.get("salary", 0) < value:
                    match = False
                elif key == "max_salary" and v.get("salary", 0) > value:
                    match = False
                elif key == "keyword" and value.lower() not in text:
                    match = False
                elif key == "keywords" and not any(kw.lower() in text for kw in value):
                    match = False
                elif key == "query" and v.get("query") != value:
                    match = False
                elif key not in {"min_salary", "max_salary", "keyword", "keywords", "query"} and v.get(key) != value:
                    match = False
                if not match:
                    break
            if match:
                filtered.append(dict_to_vacancy(v))
        return filtered

    def del_data_from_file(self, criteria: Dict[str, Any]) -> None:
        """
        Удаление вакансий из JSON-файла по критериям.
        """
        all_vacancies = self._read_vacancies()
        kept: List[Dict[str, Any]] = []

        for v in all_vacancies:
            delete = False
            for key, value in criteria.items():
                if isinstance(value, str):
                    if value.lower() in str(v.get(key, "")).lower():
                        delete = True
                        break
                else:
                    if v.get(key) == value:
                        delete = True
                        break
            if not delete:
                kept.append(v)
        self._write_vacancies(kept)


class CSVVacancyStorage(AbstractVacancyStorage):
    """
    Класс для работы с хранилищем вакансий в формате CSV.
    """

    def __init__(self, filename: str = "vacancies.csv") -> None:
        """
        Инициализация CSV файла вакансий.
        """
        self._filename: Path = DATA_DIR / filename
        self._ensure_file_exists()

    @property
    def name_filename(self) -> Path:
        """
        Получение пути к CSV-файлу
        """
        return self._filename

    def _ensure_file_exists(self) -> None:
        """
        Метод для создания CSV-файла хранилища, если он не существует.
        """
        if not self._filename.exists():
            with open(self._filename, "w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(
                    f, fieldnames=["title", "salary", "url", "description", "employer_name", "area_name", "experience"]
                )
                writer.writeheader()

    def _read_vacancies(self) -> List[Dict[str, Any]]:
        """
        Метод для чтения вакансий из CSV-файла.
        """
        try:
            with open(self._filename, "r", encoding="utf-8", newline="") as f:
                reader = csv.DictReader(f)
                return [dict(row) for row in reader]
        except FileNotFoundError:
            return []

    def _write_vacancies(self, vacancies: List[Dict[str, Any]]) -> None:
        """
        Метод для записи вакансий в CSV-файл.
        """
        with open(self._filename, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(
                f, fieldnames=["title", "salary", "url", "description", "employer_name", "area_name", "experience"]
            )
            writer.writeheader()
            writer.writerows(vacancies)

    def _is_duplicate(self, existing: List[Dict[str, Any]], new: Dict[str, Any]) -> bool:
        """
        Метод для проверки дубликатов вакансий в CSV.
        """
        return any(v.get("url") == new.get("url") and v.get("title") == new.get("title") for v in existing)

    def add_data_to_file(self, vacancies: List[Vacancy]) -> None:
        """
        Добавление вакансий в CSV-файл с проверкой на дубликаты.
        """
        existing = self._read_vacancies()
        added_count = 0
        for v in vacancies:
            vacancy_dict = vacancy_to_dict(v)
            vacancy_dict["salary"] = str(vacancy_dict.get("salary", 0))
            if not self._is_duplicate(existing, vacancy_dict):
                existing.append(vacancy_dict)
                added_count += 1
        self._write_vacancies(existing)

    def get_data_from_file(self, criteria: Optional[Dict[str, Any]] = None) -> List[Vacancy]:
        """
        Получение вакансий из CSV-файла с фильтрацией по критериям.
        """
        if criteria is None:
            criteria = {}
        all_vacancies = self._read_vacancies()
        filtered: List[Vacancy] = []

        for v in all_vacancies:
            try:
                v["salary"] = int(v.get("salary", 0))
            except (ValueError, TypeError):
                v["salary"] = 0

            match = True
            for key, value in criteria.items():
                if key == "min_salary" and v.get("salary", 0) < value:
                    match = False
                    break
                elif key == "max_salary" and v.get("salary", 0) > value:
                    match = False
                    break
                elif key == "keyword" and (
                    value.lower() not in v.get("title", "").lower()
                    and value.lower() not in v.get("description", "").lower()
                ):
                    match = False
                    break
                elif key not in {"min_salary", "max_salary", "keyword"} and v.get(key) != value:
                    match = False
                    break
            if match:
                filtered.append(dict_to_vacancy(v))
        return filtered

    def del_data_from_file(self, criteria: Dict[str, Any]) -> None:
        """
        Удаление вакансий из CSV-файла по критериям.
        """
        all_vacancies = self._read_vacancies()
        kept: List[Dict[str, Any]] = []

        for v in all_vacancies:
            delete = False
            for key, value in criteria.items():
                if str(value).lower() in str(v.get(key, "")).lower():
                    delete = True
                    break
            if not delete:
                kept.append(v)
        self._write_vacancies(kept)
