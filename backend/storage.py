import json
from pathlib import Path


FILE_PATH = Path(__file__).with_name("workload.json")


def load_workload():

    if not FILE_PATH.exists():
        return {}

    with open(FILE_PATH, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data


def save_workload(workload):

    with open(FILE_PATH, "w", encoding="utf-8") as file:
        json.dump(workload, file, indent=4)