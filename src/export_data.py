import sys

from dialogs import export_dialog
from repositories.base import DBManager
from services.export_service import EXPORT_SOURCES
from ui.export_ui import export_menu, run_export


def main() -> int:
    args = sys.argv[1:]
    try:
        if not args:
            export_menu()
            return 0
        if args in (["-h"], ["--help"]):
            print(export_dialog.CLI_DESCRIPTION)
            print(export_dialog.CLI_USAGE)
            print(export_dialog.CLI_SOURCE_HELP)
            return 0
        if len(args) != 1 or args[0] not in EXPORT_SOURCES:
            print(export_dialog.CLI_UNKNOWN_SOURCE.format(
                source=" ".join(args), sources=", ".join(EXPORT_SOURCES)
            ))
            print(export_dialog.CLI_USAGE)
            return 2
        return 0 if run_export(args[0]) else 1
    finally:
        DBManager.close_connection()


if __name__ == "__main__":
    raise SystemExit(main())
