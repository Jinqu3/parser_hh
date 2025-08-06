import pprint

import requests
from dataclasses import dataclass

@dataclass
class VacancyData:
    name: str
    salary: float
    link: str



def retry_on_failure(times: int):
    def wraper(func):
        def wrapper1(*args, **kwargs):
            nonlocal times
            resp = None
            while times > 0:
                resp = func(*args, **kwargs)
                if resp is None:
                    times -= 1
                    print("Ошибка! Результат None",args[1] + 1)
                    continue

                if resp.status_code == 200:
                    print(f"Успешно получены вакансии на странице №{args[1] + 1}")
                    break
                else:
                    times -= 1
                    print("Ошибка!",args[1],resp.text)
            return resp
        return wrapper1
    return wraper


@retry_on_failure(3)
def fetch_hh_vacancies_on_page(url: str, page: int = 0):
    query_paramas = {
        "text":"fastapi",
        "per_page":100,
        "page":page,
    }

    try:
        resp = requests.get(url,query_paramas)
        return resp
    except Exception as e:
        print(f"⚠️ Сетевая ошибка при запросе страницы {page}: {str(e)}")
        return None


def fetch_hh_vacancies(url: str = 'https://api.hh.ru/vacancies') -> list[VacancyData]:
    page = 0
    vacancy_data = []

    while True:
        if page == 7:
            break

        resp = fetch_hh_vacancies_on_page(url,page)

        if not resp or resp.status_code != 200:
            break

        vacancies = resp.json()
        if len(vacancies['items']) == 0:
            break

        page += 1

        with open("vacancies.txt","w",encoding="utf-8") as f:
            for i,vacancy in enumerate(vacancies['items']):
                name = vacancy['name']
                salary = vacancy['salary']
                link = vacancy['apply_alternate_url']
                vacancy_data.append(VacancyData(name,salary,link))

    return vacancy_data

def main():
    vacancies = fetch_hh_vacancies()
    pprint.pprint(vacancies)


if __name__ == '__main__':
    main()
