"""Qt bindings for the application-wide language preference."""
import re

from PySide6.QtCore import QLibraryInfo, QLocale, QObject, QSignalBlocker, QTranslator, Signal, Slot
from PySide6.QtWidgets import QApplication, QComboBox, QLabel, QLineEdit, QPushButton

from trade_exporter.i18n import LANGUAGES, language, set_language, tr


class Languages(QObject):
    changed = Signal()

    def __init__(self, app):
        super().__init__(app)
        self.settings = None
        self.qt_catalog = QTranslator(self)

    def initialize(self, settings):
        self.settings = settings
        saved = settings.value("language", "ru") if settings is not None else "ru"
        self.apply(saved if isinstance(saved, str) and saved in LANGUAGES else "ru", save=False)

    def apply(self, code, *, save=True):
        set_language(code)
        app = self.parent()
        if save and self.settings is not None:
            self.settings.setValue("language", code)
            self.settings.sync()
        locale = QLocale({"ru": "ru_RU", "en": "en_US", "zh-CN": "zh_CN"}[code])
        QLocale.setDefault(locale)
        app.removeTranslator(self.qt_catalog)
        directory = QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)
        if code != "en" and self.qt_catalog.load(locale, "qtbase", "_", directory):
            app.installTranslator(self.qt_catalog)
        app.setApplicationDisplayName(tr("Расширенный брокерский отчет"))
        self.changed.emit()


def languages() -> Languages:
    app = QApplication.instance()
    if not hasattr(app, "report_languages"):
        app.report_languages = Languages(app)
    return app.report_languages


class LanguageBox(QComboBox):
    def __init__(self):
        super().__init__()
        self.setObjectName("Language")
        self.setStyleSheet("""
            QComboBox#Language {
                font-size: 12px; min-height: 20px; padding: 1px 5px;
                background: #1D202C; border: 1px solid #34394B; border-radius: 5px;
            }
            QComboBox#Language:hover, QComboBox#Language:focus { border-color: #8F7DCC; }
        """)
        for code, name in LANGUAGES.items():
            self.addItem(name, code)
        self.setMinimumWidth(112)
        self.refresh()
        self.currentIndexChanged.connect(self._select)
        languages().changed.connect(self.refresh)

    @Slot(int)
    def _select(self, index):
        if index >= 0 and self.itemData(index) != language():
            languages().apply(self.itemData(index))

    @Slot()
    def refresh(self):
        with QSignalBlocker(self):
            self.setCurrentIndex(self.findData(language()))
        self.setAccessibleName(tr("Язык"))
        self.setToolTip(tr("Язык"))


class AmountEdit(QLineEdit):
    """Keep the numeric value stable when a separator changes meaning."""

    def __init__(self):
        super().__init__()
        self.code = language()
        languages().changed.connect(self._switch_language)

    def normalized(self):
        raw = self.text().strip()
        if self.code != "ru" and re.fullmatch(r"[+]?[1-9]\d{0,2}(?:,\d{3})+(?:\.\d+)?", raw):
            return raw.replace(",", "")
        return raw

    @Slot()
    def _switch_language(self):
        # A Russian decimal such as 250,000 must not turn into 250000.
        if (self.code == "ru") != (language() == "ru") and "," in self.text():
            raw = self.normalized()
            if self.code == "ru" and raw.count(",") == 1 and "." not in raw:
                raw = raw.replace(",", ".")
            self.setText(raw)
        self.code = language()


class _TranslatedText:
    """Retain the source text so active notices can also change language."""

    def __init__(self, text):
        super().__init__()
        self.setText(text)
        languages().changed.connect(self.refresh_text)

    def setText(self, text, **values):
        self._source, self._values = text, values
        self.refresh_text()

    def refresh_text(self):
        super().setText(tr(self._source, **self._values))


class TextLabel(_TranslatedText, QLabel):
    pass


class TextButton(_TranslatedText, QPushButton):
    pass
