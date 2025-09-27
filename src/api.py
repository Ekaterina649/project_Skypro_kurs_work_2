import logging
import os
from abc import ABC, abstractmethod
from typing import Any, Dict, List

import requests
from dotenv import load_dotenv

from src.config import LOGS_DIR

load_dotenv()

logger = logging.getLogger("api")
logger.setLevel(logging.DEBUG)
file_handler = logging.FileHandler(LOGS_DIR /  "api.log", encoding="utf-8", mode="w")
file_formatter = logging.Formatter("%(asctime)s - %(module)s - %(levelname)s - %(message)s")
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)


class BaseApi(ABC):
    """ "Абстрактный класс для работы с API"""

    @abstractmethod
    def _connect(self, url: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Абстрактный Метод подключения к API"""
        pass

    @abstractmethod
    def get_vacancies(self, text: str, per_page: int = 20) -> List[Dict[str, Any]]:
        """Абстрактный Метод для получения вакансий"""
        pass


class HHServiceApi(BaseApi):
    """Класс для работы с API hh.ru."""

    BASE_URL_API = os.getenv("BASE_URL_API")

    def __init__(self) -> None:
        self._headers = {"User-Agent": "HH-User-Agent"}

    def _connect(self, url: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Метод подключения к API."""
        response = requests.get(url, headers=self._headers, params=params, timeout=10)
        logger.debug(f"Выполняется запрос к {url} с параметрами {params}")
        if response.status_code != 200:
            logger.error(f"Ошибка при запросе к API hh.ru: {response.status_code}")
            raise RuntimeError(f"Ошибка при запросе к API hh.ru: {response.status_code}")
        logger.debug("Успешный ответ от API")
        vacancies_data = response.json()
        return vacancies_data

    def get_vacancies(self, text: str, per_page: int = 20) -> List[Dict[str, Any]]:
        """Метод для получения вакансий"""
        if not self.BASE_URL_API:
            logger.error(f"BASE_URL_API не установлен")
            raise ValueError("BASE_URL_API не установлен")

        logger.info(f"Запрос вакансий по ключу '{text}', per_page={per_page}")
        params = {"text": text, "search_field": "name", "period": 1, "per_page": per_page, "page": 0}
        vacancies: List[Dict[str, Any]] = []
        while True:
            data = self._connect(self.BASE_URL_API, params)
            vacancies.extend(data.get("items", []))
            if params["page"] >= data.get("pages", 1) - 1:
                break
            params["page"] += 1

        logger.info(f"Всего получено {len(vacancies)} вакансий")
        return vacancies

