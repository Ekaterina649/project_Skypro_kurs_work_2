from typing import Dict, Any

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
        "experience": vacancy.experience
    }


def dict_to_vacancy(data: Dict[str, Any]) -> "Vacancy":
    """Создает объект Vacancy из словаря"""
    return Vacancy(
        title=data.get("title"),
        salary=data.get("salary"),
        url=data.get("url"),
        description=data.get("description"),
        employer_name=data.get("employer_name"),
        area_name=data.get("area_name"),
        experience=data.get("experience")
    )
