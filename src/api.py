import requests
from typing import Any, Dict, List
from src.config import BASE_URL_API

class HHServiceApi:
    """Класс для работы с API HeadHunter"""


    def get_vacancies(self, query: str, per_page: int = 100) -> List[Dict[str, Any]]:
        """
        Получает вакансии по запросу из API HeadHunter.
        """
        params: Dict[str, Any] = {
            "text": query,
            "per_page": per_page,
            "page": 0
        }

        try:
            response = requests.get(BASE_URL_API, params=params)
            response.raise_for_status()

            data: Dict[str, Any] = response.json()
            return data.get("items", [])

        except requests.exceptions.RequestException as e:
            print(f"Ошибка при запросе к API: {e}")
            return []

    def get_vacancies_by_page(self, query: str, page: int = 0, per_page: int = 100) -> List[Dict[str, Any]]:
        """
        Получает вакансии по запросу с указанием страницы.
        """
        params: Dict[str, Any] = {
            "text": query,
            "per_page": per_page,
            "page": page
        }

        try:
            response = requests.get(BASE_URL_API, params=params)
            response.raise_for_status()

            data: Dict[str, Any] = response.json()
            return data.get("items", [])

        except requests.exceptions.RequestException as e:
            print(f"Ошибка при запросе к API: {e}")
            return []