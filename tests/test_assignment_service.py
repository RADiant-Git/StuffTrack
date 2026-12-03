import pytest
from exceptions import AppError, ErrorCode
from services import assignment_service, employee_service
from repositories.employee_repository import EmployeeRepository


def test_transfer_employee_success():
    # Успешный перевод сотрудника
    new_assignment_id = assignment_service.transfer_employee(
        employee_id=1,
        position_id=1,
        notes="Перевод на младшего разработчика",
    )
    assert new_assignment_id > 0

    emp = EmployeeRepository.get_by_id(1)
    assert emp.current_position_id == 1

    history = assignment_service.get_history(1)
    assert history[0].position_id == 1
    assert history[0].end_date is None


def test_transfer_to_same_position():
    # Перевод на текущую должность
    with pytest.raises(AppError) as exc:
        assignment_service.transfer_employee(employee_id=1, position_id=3)
    assert exc.value.code == ErrorCode.ASSIGNMENT_SAME_POSITION


def test_transfer_fired_employee():
    # Перевод уволенного сотрудника
    employee_service.fire_employee(1)
    with pytest.raises(AppError) as exc:
        assignment_service.transfer_employee(employee_id=1, position_id=1)
    assert exc.value.code == ErrorCode.EMPLOYEE_FIRED


def test_transfer_non_existent_position():
    # Перевод на несуществующую должность
    with pytest.raises(AppError) as exc:
        assignment_service.transfer_employee(employee_id=1, position_id=9999)
    assert exc.value.code == ErrorCode.POSITION_NOT_FOUND


def test_get_history_not_found():
    # История несуществующего сотрудника
    with pytest.raises(AppError) as exc:
        assignment_service.get_history(9999)
    assert exc.value.code == ErrorCode.EMPLOYEE_NOT_FOUND

def test_transfer_rolls_back_after_career_update_error(setup_test_db, monkeypatch):
    from repositories.employee_repository import EmployeeRepository

    def fail_update(**kwargs):
        raise RuntimeError("Не удалось обновить карточку")

    monkeypatch.setattr(EmployeeRepository, "update_career_data", fail_update)
    old_employee = setup_test_db.execute(
        "SELECT * FROM employees WHERE employee_id = 1"
    ).fetchone()
    old_assignments = setup_test_db.execute(
        "SELECT * FROM assignments WHERE employee_id = 1"
    ).fetchall()

    with pytest.raises(RuntimeError, match="Не удалось обновить карточку"):
        assignment_service.transfer_employee(1, 1)

    assert setup_test_db.execute(
        "SELECT * FROM employees WHERE employee_id = 1"
    ).fetchone() == old_employee
    assert setup_test_db.execute(
        "SELECT * FROM assignments WHERE employee_id = 1"
    ).fetchall() == old_assignments
