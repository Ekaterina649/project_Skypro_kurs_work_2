import unittest
from unittest.mock import Mock, patch
from typing import Dict, Any, List

from src.api import HHServiceApi


class TestHHServiceApi(unittest.TestCase):

    @patch("src.api.requests.get")
    def test_get_vacancies_with_mock(self, mock_get: Mock) -> None:
        """Тест получения вакансий с моком API"""
        # Подготавливаем фиктивный ответ API
        fake_response_data: Dict[str, Any] = {
            "items": [
                {"name": "Python Developer", "alternate_url": "https://hh.ru/vacancy/1"},
                {"name": "Senior Python Developer", "alternate_url": "https://hh.ru/vacancy/2"},
            ],
            "pages": 1,
        }

        # Настраиваем mock для requests.get
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = fake_response_data
        mock_get.return_value = mock_response

        # Создаем экземпляр API
        api = HHServiceApi()

        # Вызываем метод get_vacancies
        vacancies: List[Dict[str, Any]] = api.get_vacancies("Python Developer", per_page=2)

        # Проверяем вызов requests.get
        mock_get.assert_called()
        called_params: Dict[str, Any] = mock_get.call_args[1]["params"]