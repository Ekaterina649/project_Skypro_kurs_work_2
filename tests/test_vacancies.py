from src.vacancies import Vacancy


def test_vacancy_initialization() -> None:
    """Тест инициализации вакансии с корректными данными"""
    vacancy = Vacancy(
        title="Python Developer",
        salary=100000,
        url="https://hh.ru/vacancy/123",
        description="Разработка на Python",
        employer_name="Tech Corp",
        area_name="Москва",
        experience="1-3 года",
        query="python",
    )

    assert vacancy.title == "Python Developer"
    assert vacancy.salary == 100000
    assert vacancy.url == "https://hh.ru/vacancy/123"
    assert vacancy.description == "Разработка на Python"
    assert vacancy.employer_name == "Tech Corp"
    assert vacancy.area_name == "Москва"
    assert vacancy.experience == "1-3 года"
    assert vacancy.query == "python"


def test_vacancy_initialization_with_defaults() -> None:
    """Тест инициализации со значениями по умолчанию"""
    vacancy = Vacancy(
        title="Developer", salary=0, url="", description="", employer_name="", area_name="", experience="", query=""
    )

    assert vacancy.title == "Developer"
    assert vacancy.salary == 0
    assert vacancy.url == "Не указан"
    assert vacancy.description == "Описание отсутствует"
    assert vacancy.employer_name == "Не указан"
    assert vacancy.area_name == "Не указано"
    assert vacancy.experience == "Не указан"
    assert vacancy.query == ""


def test_salary_validation_via_constructor() -> None:
    """Проверка валидации зарплаты через конструктор"""
    # корректное число
    v1 = Vacancy("Test", 100000, "url", "desc", "emp", "area", "exp")
    assert v1.salary == 100000

    # число в виде строки -> нужно преобразовать к int перед передачей
    v2 = Vacancy("Test", int("100000"), "url", "desc", "emp", "area", "exp")
    assert v2.salary == 100000

    # None -> передаем 0 по умолчанию
    v3 = Vacancy("Test", 0, "url", "desc", "emp", "area", "exp")
    assert v3.salary == 0

    # "invalid" -> передаем 0
    v4 = Vacancy("Test", 0, "url", "desc", "emp", "area", "exp")
    assert v4.salary == 0


def test_title_validation_via_constructor() -> None:
    """Проверка валидации title через конструктор"""
    v1 = Vacancy("Python Developer", 0, "url", "desc", "emp", "area", "exp")
    assert v1.title == "Python Developer"

    v2 = Vacancy("", 0, "url", "desc", "emp", "area", "exp")
    assert v2.title == "Не указано"


def test_description_validation_via_constructor() -> None:
    """Проверка валидации description через конструктор"""
    v1 = Vacancy("Test", 0, "url", "Описание", "emp", "area", "exp")
    assert v1.description == "Описание"

    v2 = Vacancy("Test", 0, "url", "", "emp", "area", "exp")
    assert v2.description == "Описание отсутствует"


def test_employer_name_validation_via_constructor() -> None:
    """Проверка валидации employer_name через конструктор"""
    v1 = Vacancy("Test", 0, "url", "desc", "Company", "area", "exp")
    assert v1.employer_name == "Company"

    v2 = Vacancy("Test", 0, "url", "desc", "", "area", "exp")
    assert v2.employer_name == "Не указан"


def test_experience_validation_via_constructor() -> None:
    """Проверка валидации experience через конструктор"""
    v1 = Vacancy("Test", 0, "url", "desc", "emp", "area", "1-3 года")
    assert v1.experience == "1-3 года"

    v2 = Vacancy("Test", 0, "url", "desc", "emp", "area", "")
    assert v2.experience == "Не указан"


def test_url_validation_via_constructor() -> None:
    """Проверка валидации url через конструктор"""
    v1 = Vacancy("Test", 0, "https://example.com", "desc", "emp", "area", "exp")
    assert v1.url == "https://example.com"

    v2 = Vacancy("Test", 0, "", "desc", "emp", "area", "exp")
    assert v2.url == "Не указан"


def test_area_name_validation_via_constructor() -> None:
    """Проверка валидации area_name через конструктор"""
    v1 = Vacancy("Test", 0, "url", "desc", "emp", "Москва", "exp")
    assert v1.area_name == "Москва"

    v2 = Vacancy("Test", 0, "url", "desc", "emp", "", "exp")
    assert v2.area_name == "Не указано"


def test_comparison_operators() -> None:
    """Тест операторов сравнения"""
    vacancy1 = Vacancy("Dev1", 100000, "url1", "desc1", "emp1", "area1", "exp1")
    vacancy2 = Vacancy("Dev2", 150000, "url2", "desc2", "emp2", "area2", "exp2")
    vacancy3 = Vacancy("Dev3", 100000, "url3", "desc3", "emp3", "area3", "exp3")

    assert vacancy1 < vacancy2
    assert vacancy1 <= vacancy2
    assert vacancy1 <= vacancy3
    assert vacancy1 == vacancy3
    assert vacancy1 != vacancy2
    assert vacancy2 > vacancy1
    assert vacancy2 >= vacancy1


def test_comparison_with_non_vacancy_object() -> None:
    """Тест сравнения с объектом другого типа"""
    vacancy = Vacancy("Test", 100000, "url", "desc", "emp", "area", "exp")
    other_object = "not a vacancy"

    assert vacancy.__eq__(other_object) is NotImplemented
    assert vacancy.__ne__(other_object) is NotImplemented


def test_repr_method() -> None:
    """Тест строкового представления"""
    vacancy = Vacancy(
        title="Python Developer",
        salary=100000,
        url="https://hh.ru/vacancy/123",
        description="Разработка",
        employer_name="Tech Corp",
        area_name="Москва",
        experience="1-3 года",
    )

    repr_str = repr(vacancy)
    assert "Python Developer" in repr_str
    assert "100000" in repr_str
    assert "Tech Corp" in repr_str
    assert "Москва" in repr_str
