"""Application language. Exports keep the language selected when their job started."""
from contextlib import contextmanager
from contextvars import ContextVar

from trade_exporter.message_strings import translate_message
from trade_exporter.ui_strings import STRINGS


LANGUAGES = {"ru": "Русский", "en": "English", "zh-CN": "简体中文"}
_current = "ru"
_job_language = ContextVar("report_language", default=None)


def language() -> str:
    return _job_language.get() or _current


def set_language(code: str) -> None:
    global _current
    if code not in LANGUAGES:
        raise ValueError(f"Unknown language: {code}")
    _current = code


@contextmanager
def using_language(code):
    if code not in LANGUAGES:
        raise ValueError(f"Unknown language: {code}")
    token = _job_language.set(code)
    try:
        yield
    finally:
        _job_language.reset(token)


def tr(source: str, **values) -> str:
    """Translate a UI string, then substitute user data without translating it."""
    code = language()
    text = source
    if code != "ru" and source:
        entry = STRINGS.get(source)
        text = entry[0 if code == "en" else 1] if entry else translate_message(source, code)
    return text.format(**values) if values else text
