import os
from abc import ABC, abstractmethod
from typing import Any, Dict, List
import requests
from dotenv import load_dotenv

load_dotenv()


class BaseApi(ABC):
    """Абстрактный класс для работы с API"""

    @abstractmethod
    def _connect(self, url: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Абстрактный метод подключения к API"""
        pass

    @abstractmethod
    def get_vacancies(self, text: str, per_page: int = 20) -> List[Dict[str, Any]]:
        """Абстрактный метод для получения вакансий"""
        pass


class HHServiceApi(BaseApi):
    """Класс для работы с API hh.ru."""

    BASE_URL_API = os.getenv("BASE_URL_API")

    def __init__(self) -> None:
        self._headers = {"User-Agent": "HH-User-Agent"}

    def _connect(self, url: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Метод подключения к API hh.ru"""
        try:
            response = requests.get(url, headers=self._headers, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            raise RuntimeError(f"Ошибка при запросе к API hh.ru: {e}") from e

    def get_vacancies(self, text: str, per_page: int = 20) -> List[Dict[str, Any]]:
        """Метод для получения вакансий по ключевому слову с постраничным обходом"""
        if not self.BASE_URL_API:
            raise ValueError("BASE_URL_API не установлен")

        params: Dict[str, Any] = {
            "text": text,
            "search_field": "name",
            "period": 1,
            "per_page": per_page,
            "page": 0,
        }

        vacancies: List[Dict[str, Any]] = []

        while True:
            data = self._connect(self.BASE_URL_API, params)
            vacancies.extend(data.get("items", []))

            if params["page"] >= data.get("pages", 1) - 1:
                break

            params["page"] += 1

        return vacancies
