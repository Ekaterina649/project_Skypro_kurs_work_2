import csv
import json
import os
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from src.config import DATA_DIR
from src.converters import dict_to_vacancy, vacancy_to_dict
from src.vacancies import Vacancy

import logging

from src.config import LOGS_DIR

logger = logging.getLogger("vacancy_storage")
logger.setLevel(logging.DEBUG)
file_handler = logging.FileHandler(LOGS_DIR /  "vacancy_storage.log", encoding="utf-8", mode="w")
file_formatter = logging.Formatter("%(asctime)s - %(module)s - %(levelname)s - %(message)s")
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)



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
        self._filename = DATA_DIR / filename
        self._ensure_file_exists()
        logger.debug(f"Инициализирован JSONVacancyStorage с файлом {self._filename}")

    def _ensure_file_exists(self) -> None:
        """Создает JSON-файл, если он не существует."""
        if not os.path.exists(self._filename):
            with open(self._filename, "w", encoding="utf-8") as f:
                json.dump([], f)
            logger.info(f"Создан новый JSON-файл: {self._filename}")

    def _read_vacancies(self) -> List[Dict[str, Any]]:
        """Чтение вакансий из JSON-файла."""
        try:
            with open(self._filename, "r", encoding="utf-8") as f:
                data = json.load(f)
                logger.debug(f"Прочитано {len(data)} вакансий из {self._filename}")
                return data if isinstance(data, list) else []
        except FileNotFoundError:
            logger.error(f"Файл {self._filename} не найден.")
            return []
        except json.JSONDecodeError:
            logger.error(f"Ошибка чтения JSON в {self._filename}")
            return []

    def _write_vacancies(self, vacancies: List[Dict[str, Any]]) -> None:
        """  Запись вакансий в JSON-файл."""
        with open(self._filename, "w", encoding="utf-8") as f:
            json.dump(vacancies, f, indent=2, ensure_ascii=False)
        logger.info(f"Записано {len(vacancies)} вакансий в {self._filename}")

    def _is_duplicate(self, existing_vacancies: List[Dict[str, Any]], new_vacancy: Dict[str, Any]) -> bool:
        """  Проверка наличия дубликата вакансии в списке."""
        for vacancy in existing_vacancies:
            if vacancy.get("url") == new_vacancy.get("url") and vacancy.get("title") == new_vacancy.get("title"):
                logger.debug(f"Найдена дублирующая вакансия: {new_vacancy.get('title')}")
                return True
        return False

    def add_data_to_file(self, vacancies: List[Vacancy]) -> None:
        """Добавление вакансий в JSON-файл с проверкой на дубликаты."""
        existing_vacancies = self._read_vacancies()
        added_count = 0
        for v in vacancies:
            vacancy_dict = vacancy_to_dict(v)
            vacancy_dict["query"] = getattr(v, "_query", None)
            if not self._is_duplicate(existing_vacancies, vacancy_dict):
                existing_vacancies.append(vacancy_dict)
                added_count += 1
        self._write_vacancies(existing_vacancies)
        logger.info(f"Добавлено {added_count} новых вакансий (всего: {len(existing_vacancies)})")

    def get_data_from_file(self, criteria: Optional[Dict[str, Any]] = None) -> List[Vacancy]:
        """ Получение вакансий из JSON-файла с фильтрацией по критериям."""
        if criteria is None:
            criteria = {}
        received_vacancies = self._read_vacancies()
        filtered_vacancies = []

        for vacancy in received_vacancies:
            match = True
            for key, value in criteria.items():
                text = (vacancy.get("title", "") + " " + vacancy.get("description", "")).lower()
                if key == "min_salary" and vacancy.get("salary", 0) < value:
                    match = False
                elif key == "max_salary" and vacancy.get("salary", 0) > value:
                    match = False
                elif key == "keyword" and value.lower() not in text:
                    match = False
                elif key == "keywords" and not any(kw.lower() in text for kw in value):
                    match = False
                elif key == "query" and vacancy.get("query") != value:
                    match = False
                elif key not in {"min_salary", "max_salary", "keyword", "keywords", "query"} and vacancy.get(key) != value:
                    match = False
                if not match:
                    break
            if match:
                filtered_vacancies.append(dict_to_vacancy(vacancy))

        logger.info(f"Найдено {len(filtered_vacancies)} вакансий по критериям {criteria}")
        return filtered_vacancies

    def del_data_from_file(self, criteria: Dict[str, Any]) -> None:
        """Удаление вакансий из JSON-файла по критериям.
        Если значение в criteria — строка, ищем по подстроке (без учёта регистра).
        Если значение число/другое — удаляем по точному совпадению.
        """
        vacancies = self._read_vacancies()
        vacancies_to_keep = []

        for vacancy in vacancies:
            match = True
            for key, value in criteria.items():
                vacancy_value = vacancy.get(key)

                if isinstance(value, str):
                    # проверяем подстроку без регистра
                    if value.lower() not in str(vacancy_value).lower():
                        match = True  # оставить
                    else:
                        match = False  # удалить
                        break
                else:
                    # точное совпадение для чисел и т.д
                    if vacancy_value == value:
                        match = False
                        break

            if match:
                vacancies_to_keep.append(vacancy)

        self._write_vacancies(vacancies_to_keep)
        logger.info(f"Удалено {len(vacancies) - len(vacancies_to_keep)} вакансий по критериям {criteria}")


class CSVVacancyStorage(AbstractVacancyStorage):
    """Класс для работы с CSV-файлами вакансий"""

    def __init__(self, filename: str = "vacancies.csv") -> None:
        self._filename = DATA_DIR / filename
        self._ensure_file_exists()
        logger.debug(f"Инициализирован CSVVacancyStorage с файлом {self._filename}")

    @property
    def name_filename(self):
        return self._filename

    def _ensure_file_exists(self) -> None:
        """Создает CSV-файл если он не существует"""
        if not os.path.exists(self._filename):
            with open(self._filename, mode="w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(
                    f, fieldnames=["title", "salary", "url", "description", "employer_name", "area_name", "experience"]
                )
                writer.writeheader()
            logger.debug(f"Создан CSV-файл для сохранения вакансий {self._filename}")

    def _read_vacancies(self) -> List[Dict[str, Any]]:
        """Чтение вакансий из CSV-файла"""
        try:
            with open(self._filename, mode="r", encoding="utf-8", newline="") as f:
                reader = csv.DictReader(f)
                vacancies = [dict(row) for row in reader]
                logger.debug(f"Прочитано {len(vacancies)} вакансий из {self._filename}")
                return vacancies
        except FileNotFoundError:
            logger.error(f"Ошибка чтения. CSV файл не найден: {self._filename}")
            return []

    def _write_vacancies(self, vacancies: List[Dict[str, Any]]) -> None:
        """Запись вакансий в файл CSV"""
        with open(self._filename, mode="w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(
                f, fieldnames=["title", "salary", "url", "description", "employer_name", "area_name", "experience"]
            )
            writer.writeheader()
            writer.writerows(vacancies)
        logger.info(f"Записано {len(vacancies)} вакансий в {self._filename}")

    def _is_duplicate(self, existing_vacancies: List[Dict[str, Any]], new_vacancy: Dict[str, Any]) -> bool:
        """Проверка на наличие дубликатов вакансий"""
        for vacancy in existing_vacancies:
            if vacancy.get("url") == new_vacancy.get("url") and vacancy.get("title") == new_vacancy.get("title"):
                logger.debug(f"Найдена дублирующая вакансия: {new_vacancy.get('title')}")
                return True
        return False

    def add_data_to_file(self, vacancies: List[Vacancy]) -> None:
        """Добавление вакансий в CSV-файл с проверкой на дубликаты"""
        existing_vacancies = self._read_vacancies()
        added_count = 0

        for v in vacancies:
            vacancy_dict = vacancy_to_dict(v)
            vacancy_dict["salary"] = str(vacancy_dict["salary"])
            if not self._is_duplicate(existing_vacancies, vacancy_dict):
                existing_vacancies.append(vacancy_dict)
                added_count += 1
                logger.debug(f"Добавлена новая вакансия: {v.title}")

        self._write_vacancies(existing_vacancies)
        logger.info(f"Добавлено {added_count} новых вакансий (всего: {len(existing_vacancies)})")

    def get_data_from_file(self, criteria: Optional[Dict[str, Any]] = None) -> List[Vacancy]:
        """Получение вакансий из CSV-файла с фильтрацией по критериям
        Поддерживаемые критерии:
                - min_salary: минимальная зарплата
                - max_salary: максимальная зарплата
                - keyword: ключевое слово в названии или описании
                - другие поля: точное совпадение значения"""
        if criteria is None:
            criteria = {}

        received_vacancies = self._read_vacancies()
        filtered_vacancies: List[Vacancy] = []
        logger.debug(f"Поиск вакансий по критериям: {criteria}")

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
                    if (
                            value.lower() not in vacancy.get("title", "").lower()
                            and value.lower() not in vacancy.get("description", "").lower()
                    ):
                        match = False
                        break
                elif vacancy.get(key) != value:
                    match = False
                    break

            if match:
                filtered_vacancies.append(dict_to_vacancy(vacancy))

        logger.info(f"Найдено {len(filtered_vacancies)} вакансий по критериям {criteria}")
        return filtered_vacancies

    def del_data_from_file(self, criteria: Dict[str, Any]) -> None:
        """Удаление вакансий из CSV-файла по критериям"""
        vacancies = self._read_vacancies()
        vacancies_to_keep = []
        initial_count = len(vacancies)
        logger.debug(f"Удаление вакансий по критериям: {criteria}")

        for vacancy in vacancies:
            match = True
            for key, value in criteria.items():
                if str(value).lower() not in str(v.get(field, "")).lower():
                    match = False
                    logger.debug(f"Удалена вакансия: {vacancy.get('title')}")
                    break
            if match:
                vacancies_to_keep.append(vacancy)

        self._write_vacancies(vacancies_to_keep)
        deleted = initial_count - len(vacancies_to_keep)
        logger.info(f"Удалено {deleted} вакансий по критериям {criteria}")
