# Все тексты интерфейса и консольного запуска экспорта.
MENU_HEADER = "=== Экспорт данных ==="
SOURCE_NAMES = {
    "employees": "Сотрудники",
    "departments": "Отделы",
    "positions": "Должности",
    "assignments": "История назначений",
    "users": "Пользователи",
    "roles": "Роли",
}
MENU_ITEM = "{number}. {name}"
PROMPT_SOURCE = "Выберите таблицу: "
SELECTED_SOURCE = "Выбрана таблица: {name}"
OUTPUT_FILES = "Будут созданы файлы: out/data.json, out/data.csv, out/data.xml, out/data.yaml"
OVERWRITE_WARNING = "Существующие файлы будут перезаписаны."
CONFIRM_EXPORT = "Продолжить? (д/н): "
EXPORT_SUCCESS = "Экспорт завершён. Выгружено записей: {count}."
OUTPUT_DIRECTORY = "Папка: {path}"
CLI_DESCRIPTION = "Экспорт таблицы StaffTrack в JSON, CSV, XML и YAML"
CLI_SOURCE_HELP = "Таблица для экспорта; без аргумента открывается меню выбора"
CLI_UNKNOWN_SOURCE = "Неизвестная таблица: {source}. Доступны: {sources}"
CLI_USAGE = "python src/export_data.py [таблица]"
