import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

from exceptions import AppError, ErrorCode
from repositories.base import BASE_DIR, DB_FILE
from repositories.employee_repository import EmployeeRepository
from repositories.department_repository import DepartmentRepository
from repositories.position_repository import PositionRepository
from repositories.assignment_repository import AssignmentRepository
from repositories.user_repository import UserRepository
from repositories.role_repository import RoleRepository
from utils.exporters import export_json, export_csv, export_xml, export_yaml


EXPORT_SOURCES = {
    "employees": EmployeeRepository.get_export_data,
    "departments": DepartmentRepository.get_export_data,
    "positions": PositionRepository.get_export_data,
    "assignments": AssignmentRepository.get_export_data,
    "users": UserRepository.get_export_data,
    "roles": RoleRepository.get_export_data,
}
EXPORT_WRITERS = {
    "json": export_json,
    "csv": export_csv,
    "xml": export_xml,
    "yaml": export_yaml,
}
OUT_DIR = BASE_DIR / "out"


def export_table(table_name: str, output_dir: Path | None = None) -> tuple[int, Path]:
    if table_name not in EXPORT_SOURCES:
        raise AppError(ErrorCode.EXPORT_UNKNOWN_SOURCE)
    if not DB_FILE.is_file():
        raise AppError(ErrorCode.EXPORT_DATABASE_MISSING)
    destination = Path(output_dir) if output_dir is not None else OUT_DIR
    try:
        data = EXPORT_SOURCES[table_name]()
        destination.mkdir(parents=True, exist_ok=True)
        # Подготовить все форматы до замены предыдущих результатов.
        with TemporaryDirectory(dir=destination) as staging:
            for extension, writer in EXPORT_WRITERS.items():
                writer(data, Path(staging) / f"data.{extension}")
            for extension in EXPORT_WRITERS:
                filename = f"data.{extension}"
                (Path(staging) / filename).replace(destination / filename)
    except ImportError as error:
        raise AppError(ErrorCode.EXPORT_DEPENDENCY_MISSING) from error
    except sqlite3.Error as error:
        raise AppError(ErrorCode.EXPORT_DATABASE_ERROR) from error
    except OSError as error:
        raise AppError(ErrorCode.EXPORT_WRITE_ERROR) from error
    return len(data), destination.resolve()
