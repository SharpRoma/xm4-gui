import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("XM4GUI_LANG", "en")

import pytest
from xm4_optimizer.firmware import KnownFirmware

from xm4gui.engine import device
from xm4gui.engine.events import Progress
from xm4gui.ui import main_window
from xm4gui.ui.workers import Worker

MAC = "00:11:22:33:44:55"


def status(battery=80, firmware="2.5.0"):
    return device.HeadsetStatus(MAC, firmware, battery, False)


@pytest.fixture
def window(qtbot, monkeypatch, tmp_path):
    from PySide6.QtCore import QSettings
    monkeypatch.setattr(main_window, "QSettings",
                        lambda *_: QSettings(str(tmp_path / "prefs.ini"), QSettings.Format.IniFormat))
    monkeypatch.setattr(device, "list_devices", lambda: [(MAC, "WH-1000XM4")])
    monkeypatch.setattr(device, "read_status", lambda mac: status())
    w = main_window.MainWindow()
    qtbot.addWidget(w)
    qtbot.waitUntil(lambda: w.busy is None and w.status is not None, timeout=5000)
    return w


def known_file(tmp_path, monkeypatch, version):
    monkeypatch.setattr(main_window, "identify_firmware",
                        lambda data: KnownFirmware("MDRID294300", "WH-1000XM4", version, len(data)) if data.startswith(b"OK") else None)
    path = tmp_path / "fw.bin"
    path.write_bytes(b"OK" + bytes(1000))
    return path


def test_status_is_shown(window):
    assert window.fw_label.text() == "2.5.0"
    assert window.battery_label.text() == "80%"
    assert window.device_combo.currentText() == f"WH-1000XM4  ({MAC})"


def test_flash_button_follows_file_identity(window, tmp_path, monkeypatch):
    assert not window.flash_btn.isEnabled()
    window.load_firmware(known_file(tmp_path, monkeypatch, "2.6.0"))
    assert window.flash_btn.isEnabled()
    assert "2.6.0" in window.identity_label.text()

    bad = tmp_path / "bad.bin"
    bad.write_bytes(b"nope")
    window.load_firmware(bad)
    assert not window.flash_btn.isEnabled()
    assert "Unknown" in window.identity_label.text()


def test_low_battery_blocks_flash(window, tmp_path, monkeypatch):
    window.status = status(battery=30)
    window.load_firmware(known_file(tmp_path, monkeypatch, "2.6.0"))
    assert not window.flash_btn.isEnabled()
    assert "#c0392b" in window.checks["check_battery"][0].styleSheet()


def test_same_version_is_only_a_warning(window, tmp_path, monkeypatch):
    window.load_firmware(known_file(tmp_path, monkeypatch, "2.5.0"))
    assert window.flash_btn.isEnabled()
    assert "#e6ad19" in window.checks["check_version"][0].styleSheet()


def test_progress_disables_cancel_at_commit(window):
    window.busy = "flash"
    window._on_progress(Progress("program", 50, 100, 2700))
    assert window.progress_bar.value() == 500
    assert "Step 3/6" in window.stage_label.text()
    assert window.cancel_btn.isEnabled()
    window._on_progress(Progress("commit", 0, 1))
    assert not window.cancel_btn.isEnabled()
    window.busy = None


def test_worker_forwards_signals(qtbot):
    def fn(report):
        report.log("hello")
        report.progress(Progress("backup", 1, 2))
        return 42

    worker = Worker(fn)
    logs, progress = [], []
    worker.log.connect(logs.append)
    worker.progress.connect(progress.append)
    with qtbot.waitSignal(worker.succeeded, timeout=3000) as blocker:
        worker.start()
    worker.wait()
    assert blocker.args == [42]
    assert logs == ["hello"] and progress[0].done == 1


def test_worker_reports_failure(qtbot):
    worker = Worker(lambda report: 1 / 0)
    with qtbot.waitSignal(worker.failed, timeout=3000) as blocker:
        worker.start()
    worker.wait()
    assert "division" in blocker.args[0]


def test_compare_button_reads_and_displays_active_changes(window, qtbot, tmp_path, monkeypatch):
    from xm4_optimizer.nvdm.parser import serialize_nvdm_partition
    from xm4gui.engine import compare
    from PySide6.QtWidgets import QDialog, QPlainTextEdit

    reference = tmp_path / "before.bin"
    reference.write_bytes(serialize_nvdm_partition([("config", "setting", b"old")]).ljust(compare.TOTAL_SIZE, b"\xff"))
    current = serialize_nvdm_partition([("config", "setting", b"data-to-keep-private")]).ljust(compare.TOTAL_SIZE, b"\xff")
    monkeypatch.setattr(main_window.QFileDialog, "getOpenFileName", lambda *args: (str(reference), ""))
    def live_read(mac, report):
        assert mac == MAC
        report.progress(Progress("backup", 1, 128))
        return current
    monkeypatch.setattr(compare, "read_nvdm", live_read)
    window.compare_btn.click()
    assert window.busy == "compare" and not window.flash_btn.isEnabled()
    qtbot.waitUntil(lambda: window.busy is None, timeout=5000)
    dialog = window.findChild(QDialog)
    assert dialog.isVisible()
    assert "config/setting" in dialog.findChild(QPlainTextEdit).toPlainText()
    assert "Changed: 1" in window._log_text()
    assert "data-to-keep-private" not in window._log_text()
    assert not window.backup_done
    dialog.accept()

def test_battery_threshold_rechecks_operations_and_persists(window, tmp_path, qtbot, monkeypatch):
    assert window.threshold.value() == 50
    window.status = status(battery=42)
    window.load_firmware(known_file(tmp_path, monkeypatch, "2.6.0"))
    for value, enabled in ((43, False), (42, True), (0, True), (100, False)):
        window.threshold.setValue(value)
        assert [button.isEnabled() for button in (window.flash_btn, window.backup_btn, window.compare_btn)] == [enabled]*3
        assert window.refresh_btn.isEnabled()
    other = main_window.MainWindow()
    qtbot.addWidget(other)
    qtbot.waitUntil(lambda: other.busy is None)
    assert other.threshold.value() == 100
    window.busy = "backup"
    window._update_controls()
    assert not window.threshold.isEnabled()
    window.busy = None


def test_opening_height_fits_viewport_and_respects_screen_limit(window, qtbot, monkeypatch):
    scroll = window.controls_scroll
    # Reserve space inside the scroll area like a platform style with larger insets.
    scroll.setViewportMargins(0, 0, 0, 18)
    window.show()
    qtbot.waitUntil(lambda: scroll.verticalScrollBar().maximum() == 0)
    window._headset_message("searching")
    qtbot.waitUntil(lambda: scroll.verticalScrollBar().maximum() == 0)
    limit = window.height() - 70
    monkeypatch.setattr(window, "_screen_height", lambda: limit)
    window._fit_collapsed()
    qtbot.waitUntil(lambda: window.height() == limit and scroll.verticalScrollBar().maximum() > 0)


def test_log_drawer_fits_and_copies_full_session(window, qtbot):
    from PySide6.QtWidgets import QApplication

    window.show()
    qtbot.wait(30)
    compact = window.height()
    assert not window.copy_btn.isVisible()
    window.resize(window.width(), compact + 180)
    qtbot.wait(30)
    assert window.height() == compact
    window.log_toggle.click()
    qtbot.wait(30)
    assert window.copy_btn.isVisible()
    assert window.log_view.height() >= 180
    assert window.height() > compact
    window.log_view.setMaximumBlockCount(2)
    window.append_log("first\nsecond\nlast " + MAC)
    window.copy_btn.click()
    text = QApplication.clipboard().text()
    assert "first" in text and "first" not in window.log_view.toPlainText()
    assert "last " + MAC in window.log_view.toPlainText()
    assert "last " + MAC in text
    window.log_toggle.click()
    qtbot.wait(30)
    assert not window.copy_btn.isVisible()
    assert abs(window.height() - compact) <= 5
    assert window.splitter.widget(1).height() <= window.log_toggle.height() + 15


def test_save_log_preserves_full_device_addresses(window, monkeypatch, tmp_path):
    path = tmp_path / "session.log"
    monkeypatch.setattr(main_window.QFileDialog, "getSaveFileName", lambda *args: (str(path), ""))
    entry = f"Connected devices: WH-1000XM4 ({MAC}), Mouse (ab:cd:ef:12:34:56)"
    window.append_log(entry)
    window._save_log()
    assert entry in path.read_text(encoding="utf-8").splitlines()[-1]


def test_step_stays_visible_when_expanded_log_takes_space(window, qtbot):
    from PySide6.QtWidgets import QScrollArea

    window.show()
    window.log_toggle.click()
    window.busy = "flash"
    try:
        window._on_progress(Progress("program", 50, 100, 2700))
        window.splitter.setSizes([1, 600])
        scroll = window.findChild(QScrollArea)
        scroll.verticalScrollBar().setValue(scroll.verticalScrollBar().maximum())
        for widget in (window.stage_label, window.progress_bar, window.eta_label):
            qtbot.waitUntil(lambda: widget.visibleRegion().contains(widget.rect()))
        assert "Step 3/6" in window.stage_label.text()
        assert window.log_view.isVisible()
        window.log_toggle.click()
        qtbot.waitUntil(lambda: window.stage_label.visibleRegion().contains(window.stage_label.rect()))
        window._reset_progress()
        assert not window.progress_panel.isVisible()
    finally:
        window.busy = None


def select_option(group, code):
    next(action for action in group.actions() if action.data() == code).trigger()


def test_language_switch_preserves_active_operation(window, tmp_path, monkeypatch):
    fw = known_file(tmp_path, monkeypatch, "2.6.0")
    window.load_firmware(fw)
    window.busy = "flash"
    try:
        window._on_progress(Progress("program", 50, 100, 2700))
        log = window._log_text()
        select_option(window.language_group, "ru")
        assert window.refresh_btn.text() == "Найти"
        assert "#образы-прошивки" in window.firmware_link.text()
        assert "Официальная" in window.identity_label.text()
        assert "Шаг 3/6" in window.stage_label.text()
        assert window.progress_bar.value() == 500
        assert window._log_text() == log
        assert window.fw_path == fw and window.busy == "flash"
        select_option(window.language_group, "en")
        assert window.refresh_btn.text() == "Find"
        assert "#firmware-images" in window.firmware_link.text()
        assert "Step 3/6" in window.stage_label.text()
    finally:
        window.busy = None


def test_language_defaults_to_russian_and_remembers_english(window, qtbot, monkeypatch):
    monkeypatch.delenv("XM4GUI_LANG", raising=False)
    first = main_window.MainWindow()
    qtbot.addWidget(first)
    qtbot.waitUntil(lambda: first.busy is None)
    assert first.language_group.checkedAction().data() == "ru"
    assert first.refresh_btn.text() == "Найти"
    select_option(first.language_group, "en")
    second = main_window.MainWindow()
    qtbot.addWidget(second)
    qtbot.waitUntil(lambda: second.busy is None)
    assert second.language_group.checkedAction().data() == "en"
    assert second.refresh_btn.text() == "Find"


def test_status_columns_and_firmware_filename_wrap(window, qtbot, tmp_path):
    from PySide6.QtWidgets import QStyle, QStyleOptionButton

    path = tmp_path / ("W" * 192 + ".bin")
    path.write_bytes(b"test")
    window.resize(window.minimumWidth(), window.height())
    window.show()
    window.load_firmware(path)
    for language in ("RU", "EN"):
        select_option(window.language_group, language.lower())
        option = QStyleOptionButton()
        checkbox = window.allow_unknown
        checkbox.initStyleOption(option)
        left = checkbox.x() + checkbox.style().subElementRect(
            QStyle.SubElement.SE_CheckBoxContents, option, checkbox).x()
        qtbot.waitUntil(lambda: all(label.x() == left for _, label in window.checks.values()))
        label = window.file_label
        qtbot.waitUntil(lambda: label.height() >= label.heightForWidth(label.width()))
        assert label.height() >= 3 * label.fontMetrics().height()
        assert label.y() == window.firmware_link.y()
        assert label.geometry().right() < window.firmware_link.x()

def test_unknown_file_warning_and_status_panel(window, qtbot, tmp_path):
    window.show()
    picker = window.file_label
    checkbox = window.allow_unknown
    assert picker.parentWidget() is checkbox.parentWidget()
    assert checkbox.y() >= picker.geometry().bottom()
    dot, caption = window.checks["check_file"]
    panel = caption.parentWidget()
    assert panel is not checkbox.parentWidget()
    assert all(label.parentWidget() is panel for _, label in window.checks.values())
    assert caption.accessibleDescription() == "Condition not met"
    path = tmp_path / "custom.bin"
    path.write_bytes(b"custom")
    window.load_firmware(path)
    assert "#e6ad19" in dot.styleSheet()
    assert caption.accessibleDescription() == "Warning"
    assert not window.flash_btn.isEnabled()
    checkbox.setChecked(True)
    window._update_controls()
    assert window.flash_btn.isEnabled()
    assert caption.accessibleDescription() == "Warning"
    select_option(window.language_group, "ru")
    assert panel.title() == "Статусы"
    assert caption.accessibleDescription() == "Предупреждение"


def test_log_highlights_events_and_keeps_copy_plain(window, qtbot):
    from PySide6.QtGui import QColor, QPalette
    from PySide6.QtWidgets import QApplication

    window.log_toggle.click()
    messages = [("error", "Traceback:\n    TimeoutError: <timeout>"),
                ("info", "ordinary line mentioning error"),
                ("warning", "Unknown firmware image"),
                ("success", "Integrity check passed.")]
    for level, text in messages:
        window.append_log(text, level)
    view = window.log_view
    doc = view.document()

    def colors():
        return [r[0].format.foreground().color().name() if r else None for r in
                (doc.findBlockByNumber(i).layout().formats()
                 for i in range(doc.blockCount() - 5, doc.blockCount()))]

    for background, expected in (("#ffffff", ["#ad302e", "#ad302e", None, "#856000", "#197144"]),
                                 ("#202020", ["#ff8e88", "#ff8e88", None, "#f0c75e", "#73d79d"])):
        palette = view.palette()
        palette.setColor(QPalette.ColorRole.Base, QColor(background))
        view.setPalette(palette)
        qtbot.waitUntil(lambda: colors() == expected)
    window.copy_btn.click()
    assert QApplication.clipboard().text() == view.toPlainText() + "\n"
    assert "    TimeoutError: <timeout>" in view.toPlainText()


def test_filter_keeps_full_export_and_receives_live_events(window, qtbot, tmp_path, monkeypatch):
    from PySide6.QtWidgets import QApplication

    window.show()
    assert not window.log_filter.isVisible()
    window.log_toggle.click()
    assert window.log_filter.isVisible()
    window.log_view.setMaximumBlockCount(3)
    window.append_log("earlier warning", "warning")
    for n in range(5):
        window.append_log(f"normal {n}")
    window.log_filter.click()
    assert "earlier warning" in window.log_view.toPlainText()
    assert "normal" not in window.log_view.toPlainText()
    window.append_log("completed", "success")
    window.append_log("failure\n    details", "error")
    filtered = window.log_view.toPlainText()
    assert "completed" not in filtered
    assert "failure" in filtered and "    details" in filtered
    assert window.log_view.document().lastBlock().layout().formats()
    window.copy_btn.click()
    target = tmp_path / "session.log"
    monkeypatch.setattr(main_window.QFileDialog, "getSaveFileName", lambda *args: (str(target), ""))
    window._save_log()
    exported = target.read_text()
    assert exported == QApplication.clipboard().text()
    assert all(text in exported for text in ("earlier warning", "normal 0", "normal 4", "completed", "failure", "    details"))
    window.log_toggle.click()
    window.log_toggle.click()
    assert window.log_filter.isChecked()
    window.log_filter.click()
    assert "completed" in window.log_view.toPlainText()


def test_theme_selection_persists_across_language_and_restart(window, qtbot):
    language_menu = window.language_group.parent()
    theme_menu = window.theme_group.parent()
    view = language_menu.parentWidget()
    assert window.menuBar().actions() == [view.menuAction()]
    select_option(window.language_group, "en")
    assert view.title() == "View"
    assert [action.text() for action in view.actions()] == ["Language", "Theme"]
    assert view.actions() == [language_menu.menuAction(), theme_menu.menuAction()]
    assert language_menu.actions() == window.language_group.actions()
    assert theme_menu.actions() == window.theme_group.actions()
    assert window.theme_group.checkedAction().data() == "system"
    select_option(window.theme_group, "dark")
    select_option(window.language_group, "ru")
    assert view.title() == "Вид"
    assert [action.text() for action in view.actions()] == ["Язык", "Тема"]
    assert [action.text() for action in window.theme_group.actions() if action.isChecked()] == ["Тёмная"]
    other = main_window.MainWindow()
    qtbot.addWidget(other)
    qtbot.waitUntil(lambda: other.busy is None)
    assert other.theme_group.checkedAction().data() == "dark"
    select_option(other.theme_group, "light")
    assert other.settings.value("theme") == "light"
    select_option(other.theme_group, "system")
