import json


def write_json_report(page_data, filename="report.json"):
    sorted_page_data = sorted(page_data.values(), key=lambda val: val["url"])
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(sorted_page_data, f, indent=2)
