import pickle
import subprocess
import sys
from pathlib import Path

# append path for import
if __name__ == "__main__" and Path(sys.argv[0]).suffix.lower() == ".py":
    sys.path[0] = str(Path(__file__).parent.parent.parent)

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon

from src.constants import ASSETS_DIRECTORY, TMP_DIRECTORY, IS_RUN_FROM_SOURCE
from src.infra.settings import g_settings
from src.infra.logger import set_logger
from src.infra.i18n import set_g_i18n
from src.gui.main_window_notify import init_notifier
from src.gui.main_window import MainWindow
from src.gui.color_theme import current_theme
from src.gui.app_context import app_context
from src.gui.settings_window import SettingsWindow
from src.workbench.health_check import health_check
from src.update import start_check_update_thread


if __name__ == "__main__":
    set_logger("kanban", g_settings.log_level)
    set_g_i18n(g_settings.language)

    if not IS_RUN_FROM_SOURCE:
        start_check_update_thread()

    app = QApplication([])
    app.setWindowIcon(QIcon(f"{ASSETS_DIRECTORY}/icon.png"))

    QApplication.setStyle("Fusion")

    current_theme.apply_theme(app)

    font = app.font()
    g_settings.ui_font_size and font.setPointSize(g_settings.ui_font_size)
    g_settings.ui_font_family and font.setFamily(g_settings.ui_font_family)
    app.setFont(font)

    # ask for metadata_directory and resource_directory
    if not g_settings.metadata_directory or not g_settings.resource_directory:
        settings_window = SettingsWindow()
        settings_window.show()
        settings_window.exec()

    if not g_settings.metadata_directory or not g_settings.resource_directory:
        sys.exit(0)

    # load kanban
    if IS_RUN_FROM_SOURCE:
        _, _kanban = health_check()
    else:
        from src.constants import HEALTH_CHECK_BINARY
        process = subprocess.run([str(HEALTH_CHECK_BINARY)])
        if process.returncode == 0:
            _kanban = pickle.loads(Path(TMP_DIRECTORY, "kanban").read_bytes())
            Path(TMP_DIRECTORY, "kanban").unlink()
        else:
            # health_check raise exception,
            # or maybe user manually close the cli
            sys.exit(0)

    main_window = MainWindow()
    init_notifier(main_window)

    screen = app.screens()[0]
    screen_geometry = screen.availableGeometry()
    main_window.resize(screen_geometry.width(), screen_geometry.height() * 0.5)
    main_window.move(screen_geometry.left(), screen_geometry.top())

    main_window.show()
    main_window.showMaximized()

    app_context.kanban = _kanban

    # fetch mdf_repo_info
    app_context.fetch_mdf_repo_info()

    sys.exit(app.exec())




