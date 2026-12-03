from repositories.base import get_connection


def fetch_export_data(query: str) -> list[dict]:
    """Поля с псевдонимами вида department.name собираются во вложенный объект."""
    cursor = get_connection().execute(query)
    columns = [column[0] for column in cursor.description]
    records = []
    for row in cursor.fetchall():
        record = {}
        for column, value in zip(columns, row):
            if "." in column:
                group, field = column.split(".", 1)
                record.setdefault(group, {})[field] = value
            else:
                record[column] = value
        for key, value in record.items():
            if isinstance(value, dict) and all(item is None for item in value.values()):
                record[key] = None
        records.append(record)
    return records
