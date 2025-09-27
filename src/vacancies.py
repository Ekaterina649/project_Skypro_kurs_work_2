class Vacancy:
    """Класс для создания вакансии"""

    __slots__ = ("_title", "_url", "_salary", "_description", "_employer_name", "_area_name", "_experience", "_query")

    def __init__(
        self,
        title: str,
        salary: int,
        url: str,
        description: str,
        employer_name: str,
        area_name: str,
        experience: str,
        query: str = "",
    ) -> None:
        self._title = self._validate_title(title)
        self._url = self._validate_url(url)
        self._salary = self._validate_salary(salary)
        self._description = self._validate_description(description)
        self._employer_name = self._validate_employer_name(employer_name)
        self._area_name = self._validate_area_name(area_name)
        self._experience = self._validate_experience(experience)
        self._query = query.strip()

    @property
    def query(self) -> str:
        """Возвращает поисковый запрос, по которому найдена вакансия"""
        return self._query

    @property
    def title(self) -> str:
        """Возвращает название вакансии"""
        return self._title

    @property
    def url(self) -> str:
        """Возвращает url вакансии"""
        return self._url

    @property
    def salary(self) -> int:
        """Возвращает зп по вакансии"""
        return self._salary

    @property
    def description(self) -> str:
        """Возвращает описание вакансии"""
        return self._description

    @property
    def employer_name(self) -> str:
        """Возвращает название компании, разместившей вакансию"""
        return self._employer_name

    @property
    def area_name(self) -> str:
        """Возвращает название области/региона размещения вакансии"""
        return self._area_name

    @property
    def experience(self) -> str:
        """Возвращает опыт работы"""
        return self._experience

    def _validate_salary(self, salary: int) -> int:
        """Метод валидирует и преобразует значение зарплаты"""
        try:
            return 0 if salary is None else int(salary)
        except (ValueError, TypeError):
            return 0

    def _validate_title(self, title: str) -> str:
        """Валидация названия вакансии"""
        if not title or not isinstance(title, str):
            return "Не указано"
        return title.strip()

    def _validate_description(self, description: str) -> str:
        """Валидация описания вакансии"""
        if not description or not isinstance(description, str):
            return "Описание отсутствует"
        else:
            return description

    def _validate_employer_name(self, employer_name: str) -> str:
        """Валидация названия работодателя"""
        if not employer_name or not isinstance(employer_name, str):
            return "Не указан"
        return employer_name.strip()

    def _validate_experience(self, experience: str) -> str:
        """Валидация опыта работы"""
        if not experience or not isinstance(experience, str):
            return "Не указан"
        return experience.strip()

    def _validate_url(self, url: str) -> str:
        """Валидация url"""
        if not url or not isinstance(url, str):
            return "Не указан"
        return url.strip()

    def _validate_area_name(self, area_name: str) -> str:
        """Валидация местоположения"""
        if not area_name or not isinstance(area_name, str):
            return "Не указано"
        return area_name.strip()

    def __lt__(self, other: "Vacancy") -> bool:
        """Сравнивает, является ли зарплата текущего сотрудника МЕНЬШЕ зарплаты другого сотрудника"""
        return self.salary < other.salary

    def __le__(self, other: "Vacancy") -> bool:
        """Сравнивает, является ли зарплата текущего сотрудника МЕНЬШЕ ИЛИ РАВНОЙ зарплате другого сотрудника"""
        return self.salary <= other.salary

    def __eq__(self, other: object) -> bool:
        """Сравнивает, является ли зарплата текущего сотрудника МЕНЬШЕ ИЛИ РАВНОЙ зарплате другого сотрудника"""
        if not isinstance(other, Vacancy):
            return NotImplemented
        return self.salary == other.salary

    def __ne__(self, other: object) -> bool:
        """Сравнивает, является ли зарплата текущего сотрудника НЕ РАВНОЙ зарплате другого сотрудника"""
        if not isinstance(other, Vacancy):
            return NotImplemented
        return self.salary != other.salary

    def __gt__(self, other: "Vacancy") -> bool:
        """Сравнивает, является ли зарплата текущего сотрудника БОЛЬШЕ зарплаты другого сотрудника"""
        return self.salary > other.salary

    def __ge__(self, other: "Vacancy") -> bool:
        """Сравнивает, является ли зарплата текущего сотрудника БОЛЬШЕ ИЛИ РАВНОЙ зарплате другого сотрудника"""
        return self.salary >= other.salary

    def __repr__(self) -> str:
        """Метод, представляющий строковое представление объекта в заданном формате"""
        return (
            f"Вакансия (Название {self.title}, Заработная плата {self.salary}, "
            f"Компания {self.employer_name}, Местонахождение {self.area_name})"
        )
