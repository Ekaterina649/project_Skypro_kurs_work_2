from typing import Any, Dict

from src.vacancies import Vacancy


def vacancy_to_dict(vacancy: "Vacancy") -> Dict[str, Any]:
    """Преобразует объект Vacancy в словарь для записи в JSON"""
    return {
        "title": vacancy.title,
        "salary": vacancy.salary,
        "url": vacancy.url,
        "description": vacancy.description,
        "employer_name": vacancy.employer_name,
        "area_name": vacancy.area_name,
        "experience": vacancy.experience,
        "query": vacancy.query,
    }


def dict_to_vacancy(data: Dict[str, Any]) -> "Vacancy":
    """Создает объект Vacancy из словаря"""
    return Vacancy(
        title=str(data.get("title") or "Не указано"),
        salary=int(data.get("salary") or 0),
        url=str(data.get("url") or "Не указан"),
        description=str(data.get("description") or "Описание отсутствует"),
        employer_name=str(data.get("employer_name") or "Не указан"),
        area_name=str(data.get("area_name") or "Не указано"),
        experience=str(data.get("experience") or "Не указан"),
        query=str(data.get("query") or ""),
    )
