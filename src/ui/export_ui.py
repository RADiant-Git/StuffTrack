from dialogs import common, export_dialog
from dialogs.errors import render_error
from exceptions import AppError
from services.export_service import EXPORT_SOURCES, export_table
from ui.helpers import confirm, pause


def run_export(table_name: str) -> bool:
    try:
        count, directory = export_table(table_name)
    except AppError as error:
        print(render_error(error.code, error.context))
        return False
    print(export_dialog.EXPORT_SUCCESS.format(count=count))
    print(export_dialog.OUTPUT_DIRECTORY.format(path=directory))
    return True


def export_menu() -> None:
    sources = list(EXPORT_SOURCES)
    while True:
        print()
        print(export_dialog.MENU_HEADER)
        for number, source in enumerate(sources, start=1):
            print(export_dialog.MENU_ITEM.format(
                number=number, name=export_dialog.SOURCE_NAMES[source]
            ))
        print(common.BACK)
        choice = input(export_dialog.PROMPT_SOURCE).strip()
        if choice == "0":
            return
        if choice not in {str(number) for number in range(1, len(sources) + 1)}:
            print(common.INVALID_CHOICE)
            continue
        source = sources[int(choice) - 1]
        print(export_dialog.SELECTED_SOURCE.format(name=export_dialog.SOURCE_NAMES[source]))
        print(export_dialog.OUTPUT_FILES)
        print(export_dialog.OVERWRITE_WARNING)
        if confirm(export_dialog.CONFIRM_EXPORT):
            run_export(source)
        else:
            print(common.CANCELLED)
        pause()
