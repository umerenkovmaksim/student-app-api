import json
import os
from http import HTTPStatus

import requests
from parsers.schedule_parser import parse_schedules
from pdf_extractor.parse_pdf_schedule import pdf_to_formatted_json

SCHEDULE_URL = (
    "https://www.timacad.ru/about/sveden/document/rezhim-zaniatii-obuchaiushchikhsia"
)
# API_URL = "http://138.124.114.106:8000/"
API_URL = "http://127.0.0.1:8000/"


def update_lessons(from_file=False):
    save_path = "data/schedules/"
    current_dir = os.path.dirname(__file__)
    relative_path = os.path.join(current_dir, save_path)
    os.makedirs(os.path.dirname(relative_path), exist_ok=True)

    if from_file:
        with open("data/paths.json") as f:
            paths = json.load(f)
    else:
        paths = parse_schedules(SCHEDULE_URL, relative_path, save_file=True)

    for institute, degrees in paths.items():
        for degree, path in degrees.items():
            lessons, groups = pdf_to_formatted_json(
                path, institute=institute, degree=degree
            )
            group_ids = []
            
            for group in groups:
                group_instance = requests.get(
                    f"{API_URL}groups?short_name={group[0]}&degree={group[1]}"
                ).json()
                if group_instance:
                    requests.delete(f"{API_URL}schedule/lessons?group_id={group_instance[0]["id"]}")
            
            for lesson in lessons:
                group_instance = requests.get(
                    f"{API_URL}groups?short_name={lesson["group"]["short_name"]}&degree={lesson["group"]["degree"]}"
                ).json()
                if not group_instance:
                    group_instance = requests.post(
                        f"{API_URL}groups", json=lesson["group"]
                    ).json()
                else:
                    group_instance = group_instance[0]
                lesson["group_id"] = group_instance["id"]

                if "teacher" in lesson:
                    teacher_instance = requests.get(
                        f"{API_URL}schedule/teachers?short_name={lesson["teacher"]["short_name"]}"
                    ).json()
                    if not teacher_instance:
                        teacher_instance = requests.post(
                            f"{API_URL}schedule/teachers", json=lesson["teacher"]
                        ).json()
                    else:
                        teacher_instance = teacher_instance[0]
                    lesson["teacher_id"] = teacher_instance["id"]

                res = requests.post(f"{API_URL}schedule/lessons", json=lesson)
                if res.status_code == HTTPStatus.UNPROCESSABLE_ENTITY:
                    with open("res.json", "w") as f:
                        json.dump(res.json(), f, ensure_ascii=False)


if __name__ == "__main__":
    update_lessons(from_file=True)
