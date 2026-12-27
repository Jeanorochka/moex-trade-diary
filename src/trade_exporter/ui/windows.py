from datetime import datetime
from decimal import Decimal
from functools import partial
from pathlib import Path
from zoneinfo import ZoneInfo

from PySide6.QtCore import QDate, QEvent, QLocale, QPoint, QRectF, QSize, QStandardPaths, QThread, QUrl, Qt, Signal, Slot
from PySide6.QtGui import QColor, QDesktopServices, QIcon, QPainter, QPen, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QApplication, QComboBox, QDateEdit, QDialog, QFileDialog, QFormLayout, QFrame, QGridLayout, QHBoxLayout,
    QLineEdit, QMainWindow, QProgressBar, QScrollArea,
    QTabWidget, QVBoxLayout, QWidget,
)

from trade_exporter import gui
from trade_exporter.i18n import language, tr, using_language
from trade_exporter.ui.language import AmountEdit, LanguageBox, languages
from trade_exporter.config import report_dir
from trade_exporter.services.file_analysis import analysis_worker
from trade_exporter.token_store import load_tokens, save_tokens
from trade_exporter.ui.charts import AssetChart, ResultChart
from trade_exporter.ui.tables import table
from trade_exporter.ui.theme import INK, MUTED, TITLE, button, card, label, number, tone


def _date_edit(day):
    widget = QDateEdit(QDate(day.year, day.month, day.day))
    widget.setCalendarPopup(True)
    return widget


def _field(text, widget):
    frame = QWidget()
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(6)
    layout.addWidget(label(text, "Muted"))
    layout.addWidget(widget)
    return frame


def _row(*widgets):
    frame = QWidget()
    layout = QHBoxLayout(frame)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(12)
    for widget in widgets:
        layout.addWidget(widget)
    return frame


def _window_icon(lines):
    pixmap = QPixmap(32, 32)
    pixmap.setDevicePixelRatio(2)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(QPen(QColor(INK), 1.1))
    for line in lines:
        painter.drawLine(*line)
    painter.end()
    return QIcon(pixmap)


def _settings_icon(size):
    renderer = QSvgRenderer(str(Path(__file__).parent / "icons" / "settings.svg"))
    pixmap = QPixmap(size * 2)
    pixmap.setDevicePixelRatio(2)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    renderer.render(painter, QRectF(0, 0, size.width(), size.height()))
    painter.end()

    icon = QIcon()
    for mode in (QIcon.Mode.Normal, QIcon.Mode.Active, QIcon.Mode.Disabled, QIcon.Mode.Selected):
        icon.addPixmap(pixmap, mode)
    return icon


class _WindowBar(QFrame):
    def __init__(self, window, *, state_controls=True):
        super().__init__()
        self._press_position = None
        self._drag_offset = None
        self._manual_move = False
        self.setObjectName("WindowBar")
        self.setFixedHeight(32)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(6, 0, 1, 0)
        layout.setSpacing(0)
        window.language_box = LanguageBox()
        layout.addWidget(window.language_box)
        layout.addStretch()

        controls = []
        self.maximize = None
        if state_controls:
            minimize = button("", window.showMinimized)
            minimize.setIcon(_window_icon([(4, 10, 12, 10)]))
            self.minimize = minimize
            self.maximize = button("", self._toggle_maximum)
            self._maximize_icon = _window_icon([
                (4, 4, 12, 4), (12, 4, 12, 12), (12, 12, 4, 12), (4, 12, 4, 4),
            ])
            self._restore_icon = _window_icon([
                (3, 6, 10, 6), (10, 6, 10, 13), (10, 13, 3, 13), (3, 13, 3, 6),
                (6, 3, 13, 3), (13, 3, 13, 10), (13, 10, 11, 10), (6, 3, 6, 5),
            ])
            self.set_maximized(False)
            controls.extend((minimize, self.maximize))
        close = button("", window.close)
        close.setIcon(_window_icon([(4, 4, 12, 12), (12, 4, 4, 12)]))
        self.close_button = close
        languages().changed.connect(self._translate_controls)
        self._translate_controls()
        controls.append(close)

        for control in controls:
            control.setObjectName("WindowControl")
            control.setFixedSize(38, 29)
            control.setIconSize(QSize(16, 16))
            control.setAutoDefault(False)
            layout.addWidget(control)
        close.setObjectName("WindowClose")
        self.setStyleSheet("""
            QFrame#WindowBar { background: #1D202C; }
            QPushButton#WindowControl, QPushButton#WindowClose {
                background: transparent; border: 1px solid transparent; border-radius: 4px; padding: 0;
            }
            QPushButton#WindowControl:hover { background: #342C48; }
            QPushButton#WindowControl:pressed { background: #483D63; }
            QPushButton#WindowClose:hover { background: #5D2B43; }
            QPushButton#WindowClose:pressed { background: #763850; }
            QPushButton#WindowControl:focus, QPushButton#WindowClose:focus { border-color: #765E99; }
        """)

    @Slot()
    def _translate_controls(self):
        self.close_button.setAccessibleName(tr("Закрыть"))
        self.close_button.setToolTip(tr("Закрыть"))
        if self.maximize is not None:
            self.minimize.setAccessibleName(tr("Свернуть"))
            self.minimize.setToolTip(tr("Свернуть"))
            self.set_maximized(self.window().isMaximized())

    def set_maximized(self, maximized):
        name = tr("Восстановить" if maximized else "Развернуть")
        self.maximize.setAccessibleName(name)
        self.maximize.setToolTip(name)
        self.maximize.setIcon(self._restore_icon if maximized else self._maximize_icon)

    def _toggle_maximum(self):
        window = self.window()
        if window.isMaximized():
            window.showNormal()
        else:
            window.showMaximized()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._press_position = event.globalPosition().toPoint()
            self._drag_offset = self._press_position - self.window().frameGeometry().topLeft()
            self._manual_move = False
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._press_position is None or not event.buttons() & Qt.MouseButton.LeftButton:
            return
        position = event.globalPosition().toPoint()
        window = self.window()
        if not self._manual_move:
            if (position - self._press_position).manhattanLength() < QApplication.startDragDistance():
                return
            handle = window.windowHandle()
            if handle is not None and handle.startSystemMove():
                self._press_position = None
                return
            if window.isMaximized():
                horizontal_ratio = self._drag_offset.x() / window.width()
                window.showNormal()
                self._drag_offset = QPoint(round(window.width() * horizontal_ratio), self._drag_offset.y())
            self._manual_move = True
        window.move(position - self._drag_offset)

    def mouseReleaseEvent(self, event):
        self._press_position = None
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        if self.maximize is not None and event.button() == Qt.MouseButton.LeftButton:
            self._press_position = None
            self._toggle_maximum()
            event.accept()
        else:
            super().mouseDoubleClickEvent(event)


class _WindowResizeHandle(QWidget):
    def __init__(self, edges, cursor):
        super().__init__()
        self.edges = edges
        self.setCursor(cursor)
        self._start = None

    def mousePressEvent(self, event):
        if event.button() != Qt.MouseButton.LeftButton:
            super().mousePressEvent(event)
            return
        window = self.window()
        handle = window.windowHandle()
        if handle is None or not handle.startSystemResize(self.edges):
            self._start = (event.globalPosition().toPoint(), window.geometry())
        event.accept()

    def mouseMoveEvent(self, event):
        if self._start is None or not event.buttons() & Qt.MouseButton.LeftButton:
            return
        start, geometry = self._start
        delta = event.globalPosition().toPoint() - start
        window = self.window()
        edge = Qt.Edge
        left = bool(self.edges & edge.LeftEdge)
        top = bool(self.edges & edge.TopEdge)
        horizontal = delta.x() if self.edges & (edge.LeftEdge | edge.RightEdge) else 0
        vertical = delta.y() if self.edges & (edge.TopEdge | edge.BottomEdge) else 0
        width = geometry.width() + (-horizontal if left else horizontal)
        height = geometry.height() + (-vertical if top else vertical)
        width = max(window.minimumWidth(), min(width, window.maximumWidth()))
        height = max(window.minimumHeight(), min(height, window.maximumHeight()))
        x = geometry.x() + (geometry.width() - width if left else 0)
        y = geometry.y() + (geometry.height() - height if top else 0)
        window.setGeometry(x, y, width, height)

    def mouseReleaseEvent(self, event):
        self._start = None
        super().mouseReleaseEvent(event)


class _BrokerTokensDialog(QDialog):
    save_requested = Signal(object)
    skip_requested = Signal()

    def __init__(self, parent):
        super().__init__(parent)
        self.first_launch = False
        self.requested_broker = None
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint)
        self.setMinimumWidth(440)
        self.setObjectName("BrokerTokensDialog")
        self.setStyleSheet("QDialog#BrokerTokensDialog { border: 1px solid #34394B; }")
        shell = QVBoxLayout(self)
        shell.setContentsMargins(1, 1, 1, 1)
        shell.setSpacing(0)
        shell.addWidget(_WindowBar(self, state_controls=False))
        content = QWidget()
        shell.addWidget(content)
        layout = QVBoxLayout(content)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(12)
        layout.addWidget(label("Вставьте API-токен своего брокера. Для анализа готового файла токен не нужен.", "Muted", True))
        form = QFormLayout()
        self.fields = {}
        for name, title in gui.BROKERS.items():
            field = QLineEdit()
            field.setEchoMode(QLineEdit.EchoMode.Password)
            self.fields[name] = field
            form.addRow(label(title), field)
        layout.addLayout(form)
        self.error = label("", "Error", True)
        layout.addWidget(self.error)

        actions = QHBoxLayout()
        actions.addStretch()
        self.cancel_button = button("Отмена", self._cancel)
        actions.addWidget(self.cancel_button)
        save_button = button("Сохранить", self._request_save, True)
        save_button.setDefault(True)
        actions.addWidget(save_button)
        layout.addLayout(actions)
        languages().changed.connect(self._translate)
        self._translate()

    @Slot()
    def _translate(self):
        self.setWindowTitle(tr("Токены брокеров"))
        for field in self.fields.values():
            field.setPlaceholderText(tr("Вставьте API токен"))

    def open_settings(self, tokens, *, first_launch, broker, read_failed):
        self.first_launch = first_launch
        self.requested_broker = broker
        self.cancel_button.setText("Пропустить" if first_launch else "Отмена")
        for name, field in self.fields.items():
            field.setText(tokens.get(name, ""))
        self.error.setText("Не удалось прочитать сохранённые токены. Их можно ввести заново.")
        self.error.setVisible(read_failed)
        self.open()
        self.fields[broker or next(iter(self.fields))].setFocus()

    def show_save_error(self):
        self.error.setText("Не удалось сохранить токены для этого пользователя.")
        self.error.show()

    def clear_fields(self):
        for field in self.fields.values():
            field.clear()

    @Slot()
    def _request_save(self):
        tokens = {
            name: value for name, field in self.fields.items()
            if (value := field.text().strip())
        }
        self.save_requested.emit(tokens)

    @Slot()
    def _cancel(self):
        if self.first_launch:
            self.skip_requested.emit()
        else:
            self.reject()


class _Task(QThread):
    event = Signal(str, object)

    def __init__(self, function, arguments, parent):
        super().__init__(parent)
        self.function, self.arguments = function, arguments
        self.language = language()

    def run(self):
        try:
            with using_language(self.language):
                self.function(*self.arguments, self.event.emit)
        except (Exception, SystemExit) as error:
            self.event.emit("error", gui._redact(error))


class _JobWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self._window_bar = None
        self._resize_handles = []
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint)
        self.task = None
        self.busy = False
        self.succeeded = False

    def _set_window_content(self, content):
        frame = QWidget()
        grid = QGridLayout(frame)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(0)
        grid.setRowStretch(1, 1)
        grid.setColumnStretch(1, 1)

        edge, cursor = Qt.Edge, Qt.CursorShape
        for row, column, edges, shape in (
            (0, 0, edge.TopEdge | edge.LeftEdge, cursor.SizeFDiagCursor),
            (0, 1, edge.TopEdge, cursor.SizeVerCursor),
            (0, 2, edge.TopEdge | edge.RightEdge, cursor.SizeBDiagCursor),
            (1, 0, edge.LeftEdge, cursor.SizeHorCursor),
            (1, 2, edge.RightEdge, cursor.SizeHorCursor),
            (2, 0, edge.BottomEdge | edge.LeftEdge, cursor.SizeBDiagCursor),
            (2, 1, edge.BottomEdge, cursor.SizeVerCursor),
            (2, 2, edge.BottomEdge | edge.RightEdge, cursor.SizeFDiagCursor),
        ):
            handle = _WindowResizeHandle(edges, shape)
            if row != 1:
                handle.setFixedHeight(5)
            if column != 1:
                handle.setFixedWidth(5)
            grid.addWidget(handle, row, column)
            self._resize_handles.append(handle)

        panel = QWidget()
        body = QVBoxLayout(panel)
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)
        self._window_bar = _WindowBar(self)
        body.addWidget(self._window_bar)
        body.addWidget(content, 1)
        grid.addWidget(panel, 1, 1)
        self.setCentralWidget(frame)

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() == QEvent.Type.WindowStateChange and getattr(self, "_window_bar", None) is not None:
            maximized = self.isMaximized()
            self._window_bar.set_maximized(maximized)
            for handle in self._resize_handles:
                handle.setVisible(not (maximized or self.isFullScreen()))

    def _job(self, function, arguments):
        if self.task is not None:
            return
        self.succeeded = False
        self.message.hide()
        self._set_busy(True)
        self.task = _Task(function, arguments, self)
        self.task.event.connect(self._receive, Qt.ConnectionType.QueuedConnection)
        self.task.finished.connect(self._finished)
        self.task.start()

    @Slot()
    def _finished(self):
        task = self.task
        self.task = None
        if task is not None:
            task.deleteLater()
        self._set_busy(False)

    def _set_busy(self, busy):
        self.busy = busy
        self.progress.setRange(0, 0 if busy else 1)
        if not busy:
            self.progress.setValue(1 if self.succeeded else 0)
        for widget in self.controls:
            widget.setEnabled(not busy)

    def _error(self, message):
        self.status.setText("Не удалось завершить операцию.")
        self.message.setText(str(message))
        self.message.show()

    def closeEvent(self, event):
        if self.busy:
            self.status.setText("Дождитесь завершения операции, затем закройте окно.")
            event.ignore()
        else:
            event.accept()


class ExportWindow(_JobWindow):
    def __init__(self, root_dir, *, token_path=None):
        super().__init__()
        self.root_dir = Path(root_dir).resolve()
        self.config_path = self.root_dir / "config.toml"
        self.token_path = Path(token_path) if token_path is not None else (
            Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.GenericDataLocation))
            / "moex-trade-diary" / "credentials" / "broker-tokens.dat"
        )
        self.accounts, self.cash_flows = [], []
        self.analysis_window = None
        self.result_path = None
        self.resize(1000, 700)
        self.setMinimumSize(860, 640)
        config_error = None
        try:
            config = gui._read_config(self.root_dir)
            self.timezone = ZoneInfo(str(config.get("app", {}).get("timezone", "Europe/Moscow")))
        except Exception as error:
            config, self.timezone = {}, ZoneInfo("Europe/Moscow")
            config_error = gui._redact(error, gui._secrets({}))
        today = datetime.now(self.timezone).date()
        self.tokens = gui.configured_tokens(config)
        self.tokens_saved = False
        self.token_read_failed = False
        self._token_settings_dialog = None
        try:
            if self.token_path.is_file():
                self.tokens = load_tokens(self.token_path)
                self.tokens_saved = True
        except (OSError, ValueError):
            self.token_read_failed = True
        selected = self._single_token_broker()
        if selected is None:
            selected = str(config.get("app", {}).get("broker", "auto")).strip().lower()
        destination = Path(str(config.get("app", {}).get("output_dir", "exports")))
        destination = report_dir(destination, self.root_dir)
        central = QWidget()
        self._set_window_content(central)
        shell = QHBoxLayout(central)
        shell.setContentsMargins(0, 0, 0, 0)
        shell.setSpacing(0)
        rail = QFrame()
        rail.setObjectName("Rail")
        rail.setFixedWidth(185)
        navigation = QVBoxLayout(rail)
        navigation.setContentsMargins(18, 24, 18, 20)
        navigation.setSpacing(10)
        navigation.addWidget(label("Расширенный\nброкерский отчет", "Section", True))
        navigation.addSpacing(22)
        export_nav = button("Выгрузка", lambda: None)
        export_nav.setObjectName("Nav")
        export_nav.setCheckable(True)
        export_nav.setChecked(True)
        export_nav.clicked.connect(lambda: export_nav.setChecked(True))
        navigation.addWidget(export_nav)
        self.analysis_button = button("Аналитика файла", self.open_analysis)
        self.analysis_button.setObjectName("Nav")
        navigation.addWidget(self.analysis_button)
        navigation.addStretch()
        shell.addWidget(rail)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        content.setObjectName("Content")
        scroll.setWidget(content)
        body = QVBoxLayout(content)
        body.setContentsMargins(22, 8, 22, 12)
        body.setSpacing(14)
        header = QGridLayout()
        header.setHorizontalSpacing(0)
        header.setColumnStretch(1, 1)
        heading = label("Выгрузка и аналитика", "Heading")
        heading.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.addWidget(heading, 0, 1)
        self.settings_button = button("", self._show_token_settings)
        self.settings_button.setObjectName("TokenSettings")
        icon_size = QSize(17, 17)
        self.settings_button.setIcon(_settings_icon(icon_size))
        self.settings_button.setIconSize(icon_size)
        self.settings_button.setFixedSize(32, 32)
        header.setColumnMinimumWidth(0, self.settings_button.width())
        header.addWidget(self.settings_button, 0, 2)
        body.addLayout(header)
        body.addWidget(label("Выберите счёт и период", "Muted"))
        account_card, form = card("Параметры отчёта")
        self.broker_box = QComboBox()
        self.broker_box.addItem("Выберите брокера", None)
        for name, title in gui.BROKERS.items():
            self.broker_box.addItem(title, name)
        self.broker_box.setCurrentIndex(max(0, self.broker_box.findData(selected)))
        self.broker_box.currentIndexChanged.connect(self._broker_changed)
        self.load_button = button("Загрузить счета", self._load_accounts)
        self.account_box = QComboBox()
        connection = QGridLayout()
        connection.setHorizontalSpacing(12)
        connection.addWidget(_field("Брокер", self.broker_box), 0, 0)
        connection.addWidget(self.load_button, 0, 1, alignment=Qt.AlignmentFlag.AlignBottom)
        connection.addWidget(_field("Счёт", self.account_box), 1, 0, 1, 2)
        connection.setColumnStretch(0, 1)
        form.addLayout(connection)
        self.first = _date_edit(today.replace(month=1, day=1))
        self.last = _date_edit(today)
        self.capital = AmountEdit()
        dates = QGridLayout()
        dates.setHorizontalSpacing(12)
        dates.addWidget(_field("Дата начала", self.first), 0, 0)
        dates.addWidget(_field("Дата окончания", self.last), 0, 1)
        dates.addWidget(_field("Капитал на дату начала", self.capital), 0, 2)
        for column in range(3):
            dates.setColumnStretch(column, 1)
        form.addLayout(dates)
        self.output = QLineEdit(str(destination))
        self.folder_button = button("Обзор…", self._choose_folder)
        form.addWidget(_field("Папка результатов", _row(self.output, self.folder_button)))
        body.addWidget(account_card)
        flow_card, flows = card("Пополнения и выводы")
        self.cash_flow_mode = QComboBox()
        self.cash_flow_mode.addItem("Из данных брокера", "auto")
        self.cash_flow_mode.addItem("Ввести вручную", "manual")
        self.cash_flow_mode.currentIndexChanged.connect(self._cash_flow_mode_changed)
        flows.addWidget(self.cash_flow_mode)
        self.manual_panel = QWidget()
        manual = QVBoxLayout(self.manual_panel)
        manual.setContentsMargins(0, 0, 0, 0)
        manual.setSpacing(10)
        self.flow_date = _date_edit(today)
        self.flow_kind_box = QComboBox()
        for kind, text in gui.CASH_FLOW_KINDS.items():
            self.flow_kind_box.addItem(text, kind)
        self.flow_amount = AmountEdit()
        self.add_flow_button = button("Добавить", self._add_cash_flow)
        manual.addWidget(_row(self.flow_date, self.flow_kind_box, self.flow_amount, self.add_flow_button))
        self.flow_table, self.flow_model = table(("Дата", "Операция", "Сумма"), text_columns=(1,))
        self.flow_table.setMaximumHeight(150)
        self.flow_table.setMinimumHeight(105)
        manual.addWidget(self.flow_table)
        self.remove_flow_button = button("Удалить выбранное", self._remove_cash_flow)
        manual.addWidget(self.remove_flow_button, alignment=Qt.AlignmentFlag.AlignLeft)
        manual.addWidget(label("Укажите все внешние движения за период. Ручной список заменяет данные брокера, пустой список означает отсутствие операций.", "Muted", True))
        flows.addWidget(self.manual_panel)
        body.addWidget(flow_card)
        footer, footer_layout = card()
        footer_layout.setContentsMargins(18, 13, 18, 12)
        self.start_button = button("Выгрузить и рассчитать", self._start, True)
        footer_layout.addWidget(self.start_button)
        self.progress = QProgressBar()
        self.progress.setRange(0, 1)
        self.progress.setValue(0)
        self.progress.setTextVisible(False)
        footer_layout.addWidget(self.progress)
        self.status = label("Выберите брокера и загрузите счета.", "Muted", True)
        footer_layout.addWidget(self.status)
        self.message = label("", "Error", True)
        self.message.hide()
        footer_layout.addWidget(self.message)
        self.result_buttons = _row(button("Открыть Excel", self._open_result), button("Посмотреть аналитику", self._analyze_result))
        self.result_buttons.hide()
        footer_layout.addWidget(self.result_buttons)
        body.addWidget(footer)
        body.addStretch()
        shell.addWidget(scroll, 1)
        self.controls = [self.broker_box, self.account_box, self.load_button, self.first, self.last, self.capital, self.output, self.folder_button, self.cash_flow_mode, self.start_button]
        self.controls.append(self.settings_button)
        languages().changed.connect(self._translate)
        self._translate()
        self._broker_changed()
        self._cash_flow_mode_changed()
        if config_error:
            self._error(config_error)

    @Slot()
    def _translate(self):
        self.setWindowTitle(tr(TITLE))
        self.settings_button.setAccessibleName(tr("Настройки токенов"))
        self.settings_button.setToolTip(tr("Настройки токенов"))
        self.account_box.setPlaceholderText(tr("Сначала загрузите счета"))
        self.capital.setPlaceholderText(tr("Например, 130 000"))
        self.flow_amount.setPlaceholderText(tr("Сумма"))
        self.broker_box.setItemText(0, tr("Выберите брокера"))
        for name, title in gui.BROKERS.items():
            self.broker_box.setItemText(self.broker_box.findData(name), tr(title))
        for kind, title in gui.CASH_FLOW_KINDS.items():
            self.flow_kind_box.setItemText(self.flow_kind_box.findData(kind), tr(title))
        self.cash_flow_mode.setItemText(1, tr("Ввести вручную"))
        self._update_auto_label()
        for widget in (self.first, self.last, self.flow_date):
            widget.setLocale(QLocale())
            widget.calendarWidget().setLocale(QLocale())
            widget.setDisplayFormat("dd.MM.yyyy" if language() == "ru" else "yyyy-MM-dd")

    def _single_token_broker(self):
        configured = [name for name in gui.BROKERS if self.tokens.get(name)]
        return configured[0] if len(configured) == 1 else None

    def prompt_for_tokens(self):
        if self.isVisible() and (self.token_read_failed or (not self.tokens_saved and not self.tokens)):
            self._token_settings(first_launch=True)

    @Slot()
    def _show_token_settings(self):
        self._token_settings()

    @property
    def token_dialog(self):
        dialog = self._token_settings_dialog
        return dialog if dialog is not None and dialog.isVisible() else None

    def _token_settings(self, *, first_launch=False, broker=None):
        dialog = self._token_settings_dialog
        if dialog is not None and dialog.isVisible():
            dialog.activateWindow()
            return
        if dialog is None:
            dialog = _BrokerTokensDialog(self)
            dialog.save_requested.connect(self._save_token_settings)
            dialog.skip_requested.connect(self._skip_token_setup)
            dialog.finished.connect(self._token_dialog_closed)
            self._token_settings_dialog = dialog
        dialog.open_settings(
            self.tokens, first_launch=first_launch, broker=broker, read_failed=self.token_read_failed,
        )

    @Slot(object)
    def _save_token_settings(self, tokens):
        dialog = self.token_dialog
        requested_broker = dialog.requested_broker
        try:
            save_tokens(self.token_path, tokens)
        except (OSError, ValueError):
            dialog.show_save_error()
            return
        current = self.broker_box.currentData()
        changed = self.tokens.get(current) != tokens.get(current)
        self.tokens = tokens
        self.tokens_saved = True
        self.token_read_failed = False
        if changed:
            self._broker_changed()
        selected = self._single_token_broker()
        if selected and not self.tokens.get(current):
            self.broker_box.setCurrentIndex(self.broker_box.findData(selected))
        self.message.hide()
        if not self.accounts:
            self.status.setText("Выберите брокера и загрузите счета.")
        dialog.accept()
        if requested_broker and self.tokens.get(self.broker_box.currentData()):
            self._load_accounts()

    @Slot()
    def _skip_token_setup(self):
        if not self.token_read_failed:
            try:
                save_tokens(self.token_path, {})
                self.tokens_saved = True
            except OSError:
                pass
        self.token_dialog.reject()

    @Slot(int)
    def _token_dialog_closed(self, _result):
        self._token_settings_dialog.clear_fields()

    def _broker_changed(self):
        self.accounts = []
        self.account_box.clear()
        self._update_auto_label()

    def _update_auto_label(self):
        auto_label = "Данные о движениях недоступны" if self.broker_box.currentData() == "bcs" else "Из данных брокера"
        self.cash_flow_mode.setItemText(0, tr(auto_label))

    def _cash_flow_mode_changed(self):
        manual = self.cash_flow_mode.currentData() == "manual"
        self.manual_panel.setVisible(manual)
        self.manual_panel.setEnabled(manual and not self.busy)

    def _set_busy(self, busy):
        super()._set_busy(busy)
        self._cash_flow_mode_changed()

    def _add_cash_flow(self):
        if self.busy or self.cash_flow_mode.currentData() != "manual":
            return
        try:
            flow = gui._manual_cash_flow({"date": self.flow_date.date().toString("dd.MM.yyyy"), "kind": self.flow_kind_box.currentData(), "amount": self.flow_amount.normalized()}, self.first.date().toPython(), self.last.date().toPython())
        except ValueError as error:
            self._error(error)
            return
        self.cash_flows.append(flow)
        self._refresh_flows()
        self.flow_amount.clear()
        self.message.hide()

    def _refresh_flows(self):
        self.flow_model.replace((gui._day(row["date"]), gui.CASH_FLOW_KINDS[row["kind"]], Decimal(row["amount"])) for row in self.cash_flows)

    def _remove_cash_flow(self):
        if self.busy or self.cash_flow_mode.currentData() != "manual":
            return
        selected = [self.flow_model.rows[index.row()] for index in self.flow_table.selectionModel().selectedRows()]
        for day, kind, amount in selected:
            match = next((index for index, row in enumerate(self.cash_flows) if gui._day(row["date"]) == day and gui.CASH_FLOW_KINDS[row["kind"]] == kind and Decimal(row["amount"]) == amount), None)
            if match is not None:
                del self.cash_flows[match]
        self._refresh_flows()

    def _load_accounts(self):
        name = self.broker_box.currentData()
        if not name:
            self._error("Выберите брокера.")
            return
        if not self.tokens.get(name):
            self._token_settings(broker=name)
            return
        self._broker_changed()
        worker = partial(gui.load_accounts_worker, token=self.tokens[name]) if self.tokens_saved else gui.load_accounts_worker
        self._job(worker, (self.root_dir, name))

    def _choose_folder(self):
        chosen = QFileDialog.getExistingDirectory(self, tr("Папка результатов"), self.output.text())
        if chosen:
            self.output.setText(chosen)

    def _start(self):
        name = self.broker_box.currentData()
        index = self.account_box.currentIndex()
        account_id = self.accounts[index].id if 0 <= index < len(self.accounts) else ""
        try:
            argv = gui.build_export_args(self.broker_box.currentData(), account_id, self.first.date().toString("dd.MM.yyyy"), self.last.date().toString("dd.MM.yyyy"), self.capital.normalized(), self.output.text(), self.config_path, today=datetime.now(self.timezone).date(), cash_flow_mode=self.cash_flow_mode.currentData(), cash_flows=self.cash_flows)
        except ValueError as error:
            self._error(error)
            return
        if self.tokens_saved and not self.tokens.get(name):
            self._error("Добавьте токен брокера в настройках и загрузите счета.")
            return
        self.result_buttons.hide()
        worker = partial(gui.export_worker, token=self.tokens[name]) if self.tokens_saved else gui.export_worker
        self._job(worker, (self.root_dir, argv))

    @Slot(str, object)
    def _receive(self, kind, value):
        if kind == "accounts":
            name, accounts = value
            if name == self.broker_box.currentData():
                self.accounts = accounts
                for account in accounts:
                    self.account_box.addItem(f"{account.name} · …{account.id[-6:]}")
                if accounts:
                    self.account_box.setCurrentIndex(0)
                self.succeeded = True
        elif kind == "progress":
            self.status.setText(str(value))
        elif kind == "error":
            self._error(value)
        elif kind == "result":
            self.result_path = Path(value[0] if isinstance(value, tuple) else value)
            self.succeeded = True
            self.status.setText("Готово. Отчёт сохранён в выбранной папке.")
            self.result_buttons.show()

    def _open_result(self):
        if self.result_path:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.result_path)))

    def _analyze_result(self):
        self.open_analysis(self.result_path)

    def open_analysis(self, path=None):
        if self.analysis_window is None:
            self.analysis_window = AnalysisWindow(self.root_dir)
        self.analysis_window.show()
        self.analysis_window.raise_()
        self.analysis_window.activateWindow()
        if isinstance(path, (str, Path)) and not self.analysis_window.busy:
            self.analysis_window.file_path.setText(str(path))
            self.analysis_window.analyze()

    def closeEvent(self, event):
        if self.analysis_window is not None and self.analysis_window.busy:
            self.status.setText("Дождитесь завершения анализа файла.")
            event.ignore()
            return
        if not self.busy and self.analysis_window is not None:
            self.analysis_window.close()
        super().closeEvent(event)


class _Metric(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("Card")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        self.title = label("", "Muted")
        self.value = label("—", "MetricValue")
        self.unit = label("", "Muted")
        layout.addWidget(self.title)
        layout.addWidget(self.value)
        layout.addWidget(self.unit)

    def display(self, title, value, mode, currency, colored=True):
        self.title.setText(title)
        self.value.setText(number(Decimal(str(value)) if value is not None else None, percent=mode == "percent"))
        self.value.setStyleSheet(f"color: {tone(value).name() if colored else INK};")
        self.unit.setText(currency if mode == "money" else "Доходность")


class AnalysisWindow(_JobWindow):
    def __init__(self, root_dir=None):
        super().__init__()
        self.root_dir = Path(root_dir or Path.cwd())
        self.analysis = None
        self.resize(1060, 800)
        self.setMinimumSize(860, 660)
        central = QWidget()
        self._set_window_content(central)
        body = QVBoxLayout(central)
        body.setContentsMargins(22, 20, 22, 20)
        body.setSpacing(12)
        body.addWidget(label("АНАЛИТИКА ФАЙЛА", "Eyebrow"))
        body.addWidget(label("Портфель в цифрах", "Heading"))
        source, source_layout = card()
        self.file_path = QLineEdit()
        self.file_path.returnPressed.connect(self.analyze)
        self.browse_button = button("Выбрать файл…", self._browse)
        source_layout.addWidget(_row(self.file_path, self.browse_button))
        self.capital = AmountEdit()
        self.capital.setMaximumWidth(260)
        self.start_button = button("Рассчитать аналитику", self.analyze, True)
        source_layout.addWidget(_row(_field("Начальный капитал, необязательно", self.capital), self.start_button))
        body.addWidget(source)
        self.status = label("Выберите файл. Подключение к брокеру не требуется.", "Muted", True)
        body.addWidget(self.status)
        self.progress = QProgressBar()
        self.progress.setTextVisible(False)
        self.progress.setRange(0, 1)
        self.progress.setValue(0)
        body.addWidget(self.progress)
        self.message = label("", "Error", True)
        self.message.hide()
        body.addWidget(self.message)
        self.empty = label("◎\n\nЗдесь появятся показатели, графики и сделки\nВыберите файл отчёта выше", "Muted", True)
        self.empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty.setStyleSheet(f"font-size: 15px; color: {MUTED};")
        body.addWidget(self.empty, 1)
        self.dashboard = QWidget()
        dashboard = QVBoxLayout(self.dashboard)
        dashboard.setContentsMargins(0, 0, 0, 0)
        dashboard.setSpacing(10)
        self.cards = [_Metric() for _ in range(4)]
        dashboard.addWidget(_row(*self.cards))
        self.quality = label("", "Notice", True)
        dashboard.addWidget(self.quality)
        self.tabs = QTabWidget()
        self.tabs.tabBar().setUsesScrollButtons(False)
        self.asset_chart = AssetChart()
        asset_scroll = QScrollArea()
        asset_scroll.setWidgetResizable(True)
        asset_scroll.setWidget(self.asset_chart)
        self.tabs.addTab(asset_scroll, "По активам")
        curve = QWidget()
        curve_layout = QVBoxLayout(curve)
        curve_layout.setContentsMargins(18, 16, 18, 12)
        curve_layout.addWidget(label("Накопленный результат сделок, без переоценки открытых позиций", "Muted", True))
        self.result_chart = ResultChart()
        curve_layout.addWidget(self.result_chart, 1)
        self.tabs.addTab(curve, "Динамика сделок")
        trade_page = QWidget()
        trade_layout = QVBoxLayout(trade_page)
        trade_layout.setContentsMargins(16, 16, 16, 16)
        self.search = QLineEdit()
        trade_layout.addWidget(self.search)
        self.trade_table, self.trade_model = table(("Дата", "Тикер", "Статус", "Вход", "Выход / Сейчас", "Финрез"), profit_columns=(5,), price_columns=(3, 4), text_columns=(2,))
        self.search.textChanged.connect(self.trade_model.filter)
        trade_layout.addWidget(self.trade_table)
        self.tabs.addTab(trade_page, "Сделки и позиции")
        leaders = QWidget()
        leaders_layout = QHBoxLayout(leaders)
        self.leader_models = []
        for heading in ("Лучшие 5", "Худшие 5"):
            frame, layout = card(heading)
            view, model = table(("Тикер", "Статус", "Финрез"), profit_columns=(2,), stretch_column=0, text_columns=(1,))
            view.setSortingEnabled(False)
            layout.addWidget(view)
            leaders_layout.addWidget(frame)
            self.leader_models.append(model)
        self.tabs.addTab(leaders, "Лидеры")
        self.metric_table, self.metric_model = table(("Показатель", "Значение", "Единица"), stretch_column=0, text_columns=(0, 2))
        self.tabs.addTab(self.metric_table, "Показатели")
        dashboard.addWidget(self.tabs, 1)
        body.addWidget(self.dashboard, 1)
        self.dashboard.hide()
        self.controls = [self.file_path, self.browse_button, self.capital, self.start_button]
        self.tab_titles = tuple(self.tabs.tabText(i) for i in range(self.tabs.count()))
        languages().changed.connect(self._translate)
        self._translate()

    @Slot()
    def _translate(self):
        self.setWindowTitle(tr("Аналитика файла · " + TITLE))
        self.file_path.setPlaceholderText(tr("Путь к Excel, CSV или TSV"))
        self.capital.setPlaceholderText(tr("Из отчёта, если указан"))
        self.search.setPlaceholderText(tr("Найти тикер или сделку…"))
        for index, title in enumerate(self.tab_titles):
            self.tabs.setTabText(index, tr(title))
        if self.analysis is not None:
            self._refresh_summary(self.analysis)
        self.asset_chart.update()
        self.result_chart.update()

    def _browse(self):
        chosen, _ = QFileDialog.getOpenFileName(self, tr("Выберите отчёт"), self.file_path.text() or str(report_dir(Path("exports"), self.root_dir)), tr("Отчёты (*.xlsx *.csv *.tsv)"))
        if chosen:
            self.file_path.setText(chosen)

    def analyze(self):
        if self.busy:
            return
        self.analysis = None
        self.dashboard.hide()
        self.empty.show()
        self.empty.setText("Выберите файл отчёта для анализа.")
        try:
            raw = self.capital.normalized()
            capital = gui._positive_decimal(raw, "Укажите положительный начальный капитал или оставьте поле пустым.") if raw else Decimal(0)
            path = Path(self.file_path.text().strip().strip('"')).expanduser()
            path = report_dir(path, self.root_dir)
            if not path.is_file():
                raise ValueError("Выберите существующий файл для анализа.")
        except ValueError as error:
            self._error(error)
            return
        self.empty.setText("Рассчитываем аналитику…")
        self._job(analysis_worker, (path, capital))

    @Slot(str, object)
    def _receive(self, kind, value):
        if kind == "progress":
            self.status.setText(str(value))
        elif kind == "error":
            self.empty.setText("Выберите другой файл или проверьте данные отчёта.")
            self._error(value)
        elif kind == "analysis":
            self.show_analysis(value)

    def show_analysis(self, result):
        self.analysis = result
        self.succeeded = True
        self.status.setText(
            "{filename} · {count} строк сделок и позиций · {currency}",
            filename=result.path.name, count=len(result.trades), currency=result.currency,
        )
        self.file_path.setText(str(result.path))
        self._refresh_summary(result)
        self.asset_chart.set_data(result.assets, result.currency)
        self.result_chart.set_data(result.daily)
        self.search.clear()
        self.trade_model.replace(result.trades)
        for model, values in zip(self.leader_models, (result.best, result.worst)):
            model.replace((row.ticker, "Открыта" if row.opened else "Закрыта", row.result) for row in values)
        metrics = []
        for text, value, fmt in result.metrics:
            amount = Decimal(str(value)) if value is not None else None
            if "%" in fmt and amount is not None:
                amount *= 100
            unit = "%" if "%" in fmt else result.currency if "#,##0" in fmt else "Коэффициент"
            metrics.append((text[:1].upper() + text[1:], amount, unit))
        self.metric_model.replace(metrics)
        self.empty.hide()
        self.dashboard.show()

    def _refresh_summary(self, result):
        for index, (widget, values) in enumerate(zip(self.cards, result.cards)):
            widget.display(*values, result.currency, colored=not (result.portfolio_period and index == 0))
        self.quality.setText(" ".join(tr(message) for message in result.quality))
        self.quality.setVisible(bool(result.quality))
