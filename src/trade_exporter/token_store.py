"""Persist desktop broker tokens in the current user's application data."""

from __future__ import annotations

import ctypes
from ctypes import wintypes
import json
import os
import re
import secrets
import sys
import tempfile
from collections.abc import Mapping
from contextlib import ExitStack
from pathlib import Path


class _DataBlob(ctypes.Structure):
    _fields_ = [("size", wintypes.DWORD), ("data", ctypes.POINTER(wintypes.BYTE))]


def _windows_dpapi(data: bytes, *, encrypt: bool) -> bytes:
    crypt32 = ctypes.WinDLL("crypt32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    blob_pointer = ctypes.POINTER(_DataBlob)
    operation = crypt32.CryptProtectData if encrypt else crypt32.CryptUnprotectData
    description_type = wintypes.LPCWSTR if encrypt else ctypes.POINTER(wintypes.LPWSTR)
    operation.argtypes = (
        blob_pointer, description_type, blob_pointer, ctypes.c_void_p,
        ctypes.c_void_p, wintypes.DWORD, blob_pointer,
    )
    operation.restype = wintypes.BOOL
    kernel32.LocalFree.argtypes = (ctypes.c_void_p,)
    kernel32.LocalFree.restype = ctypes.c_void_p

    buffer = ctypes.create_string_buffer(data)
    source = _DataBlob(len(data), ctypes.cast(buffer, ctypes.POINTER(wintypes.BYTE)))
    result = _DataBlob()
    ui_forbidden = 0x01
    if not operation(ctypes.byref(source), None, None, None, None, ui_forbidden, ctypes.byref(result)):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        return ctypes.string_at(result.data, result.size)
    finally:
        kernel32.LocalFree(result.data)


_MACOS = sys.platform == "darwin"
_MARKER = b"keychain-v1:"


def _mac_keychain(action: str, account: bytes, data: bytes = b"") -> bytes | None:
    """Use one local generic-password item per settings file, without a subprocess."""
    cf = ctypes.CDLL("/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation")
    security = ctypes.CDLL("/System/Library/Frameworks/Security.framework/Security")
    ptr, index, status = ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_int32

    def bind(function, result, *args):
        function.restype = result
        function.argtypes = args

    bind(cf.CFDictionaryCreateMutable, ptr, ptr, index, ptr, ptr)
    bind(cf.CFDictionarySetValue, None, ptr, ptr, ptr)
    bind(cf.CFStringCreateWithCString, ptr, ptr, ctypes.c_char_p, ctypes.c_uint32)
    bind(cf.CFDataCreate, ptr, ptr, ctypes.c_char_p, index)
    bind(cf.CFGetTypeID, ctypes.c_size_t, ptr)
    bind(cf.CFDataGetTypeID, ctypes.c_size_t)
    bind(cf.CFDataGetLength, index, ptr)
    bind(cf.CFDataGetBytePtr, ptr, ptr)
    bind(cf.CFRelease, None, ptr)
    bind(security.SecItemCopyMatching, status, ptr, ctypes.POINTER(ptr))
    bind(security.SecItemUpdate, status, ptr, ptr)
    bind(security.SecItemAdd, status, ptr, ctypes.POINTER(ptr))
    bind(security.SecItemDelete, status, ptr)

    def check(code):
        if code:
            raise OSError(f"Keychain operation failed (OSStatus {code})")

    with ExitStack() as refs:
        def owned(value):
            if not value:
                raise OSError("Keychain returned no data")
            refs.callback(cf.CFRelease, value)
            return value

        def dictionary():
            # These two symbols export callback structures, not pointer variables.
            keys = ctypes.addressof(ctypes.c_byte.in_dll(cf, "kCFTypeDictionaryKeyCallBacks"))
            values = ctypes.addressof(ctypes.c_byte.in_dll(cf, "kCFTypeDictionaryValueCallBacks"))
            return owned(cf.CFDictionaryCreateMutable(None, 0, keys, values))

        def set_value(target, name, value):
            cf.CFDictionarySetValue(target, ptr.in_dll(security, name), value)

        query = dictionary()
        set_value(query, "kSecClass", ptr.in_dll(security, "kSecClassGenericPassword"))
        set_value(query, "kSecAttrService", owned(cf.CFStringCreateWithCString(
            None, b"MOEX Trade Diary", 0x08000100)))
        set_value(query, "kSecAttrAccount", owned(cf.CFStringCreateWithCString(
            None, account, 0x08000100)))
        not_found = -25300  # errSecItemNotFound
        if action == "delete":
            code = security.SecItemDelete(query)
            if code != not_found:
                check(code)
        elif action == "save":
            blob = owned(cf.CFDataCreate(None, data, len(data)))
            changes = dictionary()
            set_value(changes, "kSecValueData", blob)
            code = security.SecItemUpdate(query, changes)
            if code == not_found:
                set_value(query, "kSecValueData", blob)
                code = security.SecItemAdd(query, None)
            check(code)
        elif action == "load":
            set_value(query, "kSecReturnData", ptr.in_dll(cf, "kCFBooleanTrue"))
            result = ptr()
            check(security.SecItemCopyMatching(query, ctypes.byref(result)))
            blob = owned(result.value)
            if cf.CFGetTypeID(blob) != cf.CFDataGetTypeID():
                raise OSError("Invalid Keychain result")
            length, address = cf.CFDataGetLength(blob), cf.CFDataGetBytePtr(blob)
            if not address or length <= 0:
                raise OSError("Empty Keychain result")
            return ctypes.string_at(address, length)
        else:
            raise ValueError("Invalid Keychain operation")


def _account(marker: bytes) -> bytes | None:
    account = marker.removeprefix(_MARKER)
    if marker.startswith(_MARKER) and re.fullmatch(rb"[0-9a-f]{32}", account):
        return account
    return None


def load_tokens(path: Path) -> dict[str, str]:
    try:
        data = path.read_bytes()
    except FileNotFoundError:
        return {}
    if _MACOS:
        account = _account(data)
        if account:
            data = _mac_keychain("load", account)
    elif os.name == "nt":
        data = _windows_dpapi(data, encrypt=False)
    tokens = json.loads(data)
    if not isinstance(tokens, dict) or any(
        not isinstance(token, str) for token in tokens.values()
    ):
        raise ValueError("Invalid broker token cache")
    # Migrate nonempty caches left by older macOS source installations.
    if _MACOS and tokens and not account:
        save_tokens(path, tokens)
    return tokens


def save_tokens(path: Path, tokens: Mapping[str, str]) -> None:
    data = json.dumps(dict(tokens), ensure_ascii=False).encode("utf-8")
    if _MACOS:
        try:
            account = _account(path.read_bytes())
        except FileNotFoundError:
            account = None
        if not tokens:
            if account:
                _mac_keychain("delete", account)
            # Remember "Skip" without storing credentials or opening Keychain.
            _write_cache(path, b"{}")
        elif account:
            _mac_keychain("save", account, data)
        else:
            account = secrets.token_hex(16).encode("ascii")
            _mac_keychain("save", account, data)
            try:
                _write_cache(path, _MARKER + account)
            except OSError:
                _mac_keychain("delete", account)
                raise
        return
    if os.name == "nt":
        data = _windows_dpapi(data, encrypt=True)
    _write_cache(path, data)


def _write_cache(path: Path, data: bytes) -> None:
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if os.name == "posix":
        path.parent.chmod(0o700)

    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
            temporary_path = Path(temporary.name)
            temporary.write(data)
            temporary.flush()
            os.fsync(temporary.fileno())
        temporary_path.replace(path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
