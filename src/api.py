import os
from abc import ABC, abstractmethod
from typing import List, Dict, Any
import requests
from dotenv import load_dotenv

load_dotenv()

class BaseApi(ABC):
    """"Абстрактный класс для работы с API"""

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
        response = requests.get(url,headers=self._headers,params=params,timeout=10)
        if response.status_code != 200:
            raise RuntimeError(f"Ошибка при запросе к API hh.ru: {response.status_code}")
        vacancies_data = response.json()
        return vacancies_data

    def get_vacancies(self, text: str, per_page: int = 20) -> List[Dict[str, Any]]:
        """Метод для получения вакансий"""
        if not self.BASE_URL_API:
            raise ValueError("BASE_URL_API не установлен")

        params = {
            'text': text,
            'search_field': 'name',
            'period': 1,
            'per_page': per_page,
            'page': 0
        }
        vacancies: List[Dict[str, Any]] = []
        while True:
            data = self._connect(self.BASE_URL_API, params)
            vacancies.extend(data.get("items", []))
            if params["page"] >= data.get("pages", 1) - 1:
                break
            params["page"] += 1

        return vacancies


if __name__ == "__main__":

    hh_api = HHServiceApi()
    try:
        vacancies = hh_api.get_vacancies("Python Developer", per_page=1)
        print(f"Найдено вакансий: {len(vacancies)}")
        print(vacancies[0])
    except Exception as e:
        print(f"Ошибка: {e}")