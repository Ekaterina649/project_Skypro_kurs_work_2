import logging

from src.api import HHServiceApi
from src.config import LOGS_DIR
from src.vacancies import Vacancy
from src.vacancy_storage import JSONVacancyStorage


logger = logging.getLogger("user_interface")
logger.setLevel(logging.DEBUG)
file_handler = logging.FileHandler(LOGS_DIR /  "user_interface.log", encoding="utf-8", mode="w")
file_formatter = logging.Formatter("%(asctime)s - %(module)s - %(levelname)s - %(message)s")
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)

def fetch_and_save_vacancies(api, storage, last_query_holder):
    """Запрашивает вакансии у API и сохраняет в файл"""
    query = input("Введите поисковый запрос: ")
    last_query_holder["last_query"] = query # Сохраняем последний запрос


    vacancies_data = api.get_vacancies(query)
    logger.info(f"Запрос вакансий у к API hh.ru. query: {query}")
    vacancies = []
    for v in vacancies_data:
        vacancy = Vacancy(
            title=v.get("name"),
            salary=(v.get("salary") or {}).get("from") or 0,
            url=v.get("alternate_url"),
            description=v.get("snippet", {}).get("responsibility", ""),
            employer_name=v.get("employer", {}).get("name", ""),
            area_name=v.get("area", {}).get("name", ""),
            experience=v.get("experience", {}).get("name", "")
        )
        # Сохраняем query внутри вакансии
        vacancy._query = query
        vacancies.append(vacancy)

    storage.add_data_to_file(vacancies)
    logger.debug(f"Сохранено {len(vacancies)} вакансий в файл {storage._filename}.")
    print(f"Сохранено {len(vacancies)} вакансий в файл {storage._filename}.")


def main_menu():
    api = HHServiceApi()
    storage = JSONVacancyStorage()
    last_query_holder = {"last_query": None}

    print("Добро пожаловать! Сначала нужно найти вакансии по запросу.")
    fetch_and_save_vacancies(api, storage, last_query_holder)

    while True:
        print("\nВыберите действие:")
        print("1. Показать топ N вакансий по зарплате")
        print("2. Найти вакансии по ключевым словам")
        print("3. Удалить вакансии по критерию")
        print("4. Найти вакансии заново")
        print("0. Выход")

        choice = input("Введите цифру: ")

        if choice == "1":
            n = int(input("Введите количество вакансий: "))
            vacancies = storage.get_data_from_file({"query": last_query_holder["last_query"]})
            top_vacancies = sorted(vacancies, reverse=True)[:n]
            logger.info(f"Показаны топ-{n} вакансий по зарплате")
            for v in top_vacancies:
                print(v)

        elif choice == "2":
            keywords = input("Введите ключевые слова (через пробел): ").split()
            criteria = {"query": last_query_holder["last_query"]}
            if len(keywords) == 1:
                criteria["keyword"] = keywords[0]
            else:
                criteria["keywords"] = keywords
            filtered = storage.get_data_from_file(criteria)
            logger.info(f"Поиск по ключевым словам: {keywords}, найдено {len(filtered)} вакансий")
            for v in filtered:
                print(v)

        elif choice == "3":
            field = input("Введите поле для удаления: ")
            value = input("Введите значение: ")
            storage.del_data_from_file({field: value})
            logger.info(f"Удалены вакансии по критерию {field}={value}")
            print("Вакансии удалены.")

        elif choice == "4":
            fetch_and_save_vacancies(api, storage, last_query_holder)

        elif choice == "0":
            logger.info("Программа завершена пользователем")
            print("Вы вышли из программы")
            break

        else:
            logger.warning(f"Неверный выбор пользователя: {choice}")
            print("Неверный выбор. Попробуйте еще раз")



