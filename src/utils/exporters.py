import csv
import json
from pathlib import Path
from xml.etree import ElementTree as ET


def export_json(data: list[dict], path: Path) -> None:
    with path.open("w", encoding="utf-8") as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def _flatten(record: dict, prefix: str = "") -> dict:
    result = {}
    for key, value in record.items():
        name = f"{prefix}.{key}" if prefix else key
        if isinstance(value, dict):
            result.update(_flatten(value, name))
        elif isinstance(value, list):
            result[name] = json.dumps(value, ensure_ascii=False)
        else:
            result[name] = value
    return result


def export_csv(data: list[dict], path: Path) -> None:
    rows = [_flatten(record) for record in data]
    fields = list(dict.fromkeys(key for row in rows for key in row))
    # Если связь отсутствует в одной записи, используем колонки вложенных полей.
    groups = {key for key in fields if any(other.startswith(key + ".") for other in fields)}
    fields = [key for key in fields if key not in groups]
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        if fields:
            writer.writeheader()
        for row in rows:
            writer.writerow({key: value for key, value in row.items() if key not in groups})


def _xml_value(element: ET.Element, value) -> None:
    if isinstance(value, dict):
        for key, item in value.items():
            _xml_value(ET.SubElement(element, key), item)
    elif isinstance(value, list):
        for item in value:
            _xml_value(ET.SubElement(element, "item"), item)
    elif value is None:
        element.set("{http://www.w3.org/2001/XMLSchema-instance}nil", "true")
    elif isinstance(value, bool):
        element.text = str(value).lower()
    else:
        element.text = str(value)


def export_xml(data: list[dict], path: Path) -> None:
    root = ET.Element("records")
    for record in data:
        _xml_value(ET.SubElement(root, "record"), record)
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def export_yaml(data: list[dict], path: Path) -> None:
    import yaml

    with path.open("w", encoding="utf-8") as stream:
        yaml.safe_dump(data, stream, allow_unicode=True, sort_keys=False)
