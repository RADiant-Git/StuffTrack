import builtins
import csv
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

import pytest
import yaml

from exceptions import AppError, ErrorCode
from repositories.base import DBManager
from services import export_service
from ui import export_ui
from dialogs import common, export_dialog


@pytest.fixture(autouse=True)
def export_database_path(monkeypatch):
    # Данные берутся из in-memory фикстуры, без зависимости от рабочей БД.
    monkeypatch.setattr(export_service, "DB_FILE", Path(__file__))


@pytest.mark.parametrize("source", export_service.EXPORT_SOURCES)
def test_all_tables_in_four_formats(source, tmp_path):
    expected = export_service.EXPORT_SOURCES[source]()
    destination = tmp_path / "out"
    count, directory = export_service.export_table(source, destination)
    assert count == len(expected)
    assert directory == destination.resolve()
    assert {path.name for path in directory.iterdir()} == {
        "data.json", "data.csv", "data.xml", "data.yaml"
    }
    assert json.loads((directory / "data.json").read_text(encoding="utf-8")) == expected
    assert yaml.safe_load((directory / "data.yaml").read_text(encoding="utf-8")) == expected
    root = ET.parse(directory / "data.xml").getroot()
    assert len(root.findall("record")) == count
    with (directory / "data.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == count
    if source == "employees":
        assert expected[0]["department"]["name"] == "Отдел кадров"
        assert rows[0]["department.name"] == "Отдел кадров"
        assert root.findtext("record/department/name") == "Отдел кадров"
    if source == "users":
        assert all("password_hash" not in row for row in expected)
        assert expected[0]["role"]["name"] == "Администратор"


def test_special_characters_and_missing_department(tmp_path):
    conn = DBManager.get_connection()
    name = 'Иванов, "Алексей" & <Павлович>\nВторая строка'
    conn.execute("UPDATE Employees SET full_name = ?, department_id = NULL WHERE employee_id = 1", (name,))
    export_service.export_table("employees", tmp_path)
    data = json.loads((tmp_path / "data.json").read_text(encoding="utf-8"))
    assert data[0]["department"] is None
    assert data[0]["full_name"] == name
    with (tmp_path / "data.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert rows[0]["department.name"] == ""
    assert rows[0]["full_name"] == name
    root = ET.parse(tmp_path / "data.xml").getroot()
    assert root.findtext("record/full_name") == name
    assert root.find("record/department").get("{http://www.w3.org/2001/XMLSchema-instance}nil") == "true"
    assert yaml.safe_load((tmp_path / "data.yaml").read_text(encoding="utf-8")) == data


def test_empty_table_and_overwrite(tmp_path):
    export_service.export_table("employees", tmp_path)
    DBManager.get_connection().execute("DELETE FROM Employees")
    count, _ = export_service.export_table("employees", tmp_path)
    assert count == 0
    assert json.loads((tmp_path / "data.json").read_text(encoding="utf-8")) == []
    assert yaml.safe_load((tmp_path / "data.yaml").read_text(encoding="utf-8")) == []
    assert len(ET.parse(tmp_path / "data.xml").getroot()) == 0
    with (tmp_path / "data.csv").open(encoding="utf-8-sig", newline="") as stream:
        assert list(csv.DictReader(stream)) == []


def test_missing_database_does_not_create_file(monkeypatch, tmp_path):
    missing = tmp_path / "missing.db"
    monkeypatch.setattr(export_service, "DB_FILE", missing)
    with pytest.raises(AppError) as error:
        export_service.export_table("employees", tmp_path / "out")
    assert error.value.code == ErrorCode.EXPORT_DATABASE_MISSING
    assert not missing.exists()
    assert not (tmp_path / "out").exists()


def test_unknown_source(tmp_path):
    with pytest.raises(AppError) as error:
        export_service.export_table("invalid", tmp_path)
    assert error.value.code == ErrorCode.EXPORT_UNKNOWN_SOURCE


def test_write_failure(monkeypatch, tmp_path):
    destination = tmp_path / "file"
    destination.write_text("existing", encoding="utf-8")
    with pytest.raises(AppError) as error:
        export_service.export_table("employees", destination)
    assert error.value.code == ErrorCode.EXPORT_WRITE_ERROR
    assert destination.read_text(encoding="utf-8") == "existing"


def test_missing_yaml_keeps_previous_files(monkeypatch, tmp_path):
    def unavailable(*args):
        raise ImportError("yaml")

    for extension in export_service.EXPORT_WRITERS:
        (tmp_path / f"data.{extension}").write_text("previous", encoding="utf-8")
    monkeypatch.setitem(export_service.EXPORT_WRITERS, "yaml", unavailable)
    with pytest.raises(AppError) as error:
        export_service.export_table("employees", tmp_path)
    assert error.value.code == ErrorCode.EXPORT_DEPENDENCY_MISSING
    assert all(path.read_text(encoding="utf-8") == "previous" for path in tmp_path.iterdir())


def test_export_menu_invalid_input_cancel_and_export(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(export_service, "OUT_DIR", tmp_path)
    answers = iter(["invalid", "1", "н", "", "1", "д", "", "0"])
    monkeypatch.setattr(builtins, "input", lambda prompt: next(answers))
    export_ui.export_menu()
    output = capsys.readouterr().out
    assert common.INVALID_CHOICE in output
    assert common.CANCELLED in output
    assert export_dialog.EXPORT_SUCCESS.format(count=2) in output
    assert (tmp_path / "data.json").is_file()


def test_menu_database_error_returns_to_menu(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(export_service, "DB_FILE", tmp_path / "missing.db")
    answers = iter(["1", "д", "", "0"])
    monkeypatch.setattr(builtins, "input", lambda prompt: next(answers))
    export_ui.export_menu()
    assert "База данных не найдена" in capsys.readouterr().out


def test_cli_from_another_directory(monkeypatch, tmp_path):
    import export_data

    destination = tmp_path / "project-out"
    monkeypatch.setattr(export_service, "OUT_DIR", destination)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["export_data.py", "employees"])
    assert export_data.main() == 0
    assert (destination / "data.json").is_file()


def test_admin_menu_opens_export(monkeypatch):
    from ui import admin_menu

    opened = []
    answers = iter(["10", "0"])
    monkeypatch.setattr(builtins, "input", lambda prompt: next(answers))
    monkeypatch.setattr(admin_menu, "export_menu", lambda: opened.append(True))
    admin_menu.admin_menu(None)
    assert opened == [True]
