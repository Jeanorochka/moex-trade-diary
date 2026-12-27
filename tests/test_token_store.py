import json

import pytest

from trade_exporter import token_store


@pytest.fixture
def cache(tmp_path, monkeypatch):
    monkeypatch.setattr(token_store, "_MACOS", True)
    return tmp_path / "settings" / "broker-tokens.dat"


def test_mac_save_replace_and_delete(cache, fake_keychain):
    first = {"tbank": "dummy-one", "finam": "dummy-two"}
    assert token_store.load_tokens(cache) == {}
    token_store.save_tokens(cache, first)
    marker = cache.read_bytes()
    assert marker.startswith(b"keychain-v1:") and b"dummy" not in marker
    assert token_store.load_tokens(cache) == first
    second = {"finam": "dummy-three"}
    token_store.save_tokens(cache, second)
    assert marker == cache.read_bytes()
    assert token_store.load_tokens(cache) == second
    assert [json.loads(data) for data in fake_keychain.values()] == [second]
    token_store.save_tokens(cache, {})
    assert cache.is_file() and token_store.load_tokens(cache) == {}
    assert not fake_keychain


def test_mac_first_skip_needs_no_keychain(cache, monkeypatch):
    monkeypatch.setattr(token_store, "_mac_keychain", lambda *args: pytest.fail("unexpected access"))
    token_store.save_tokens(cache, {})
    assert cache.is_file() and token_store.load_tokens(cache) == {}


def test_mac_migrates_legacy_cache(cache):
    cache.parent.mkdir()
    cache.write_text('{"bcs":"dummy-legacy"}')
    assert token_store.load_tokens(cache) == {"bcs": "dummy-legacy"}
    assert b"dummy" not in cache.read_bytes()
    assert token_store.load_tokens(cache) == {"bcs": "dummy-legacy"}


def test_mac_denied_access_never_falls_back_to_plaintext(cache, monkeypatch):
    def locked(*args):
        raise OSError("Keychain locked")

    monkeypatch.setattr(token_store, "_mac_keychain", locked)
    with pytest.raises(OSError):
        token_store.save_tokens(cache, {"finam": "dummy"})
    assert not cache.exists()
    cache.parent.mkdir()
    marker = b"keychain-v1:" + b"a" * 32
    cache.write_bytes(marker)
    with pytest.raises(OSError):
        token_store.load_tokens(cache)
    with pytest.raises(OSError):
        token_store.save_tokens(cache, {"finam": "dummy"})
    with pytest.raises(OSError):
        token_store.save_tokens(cache, {})
    assert cache.read_bytes() == marker


def test_mac_failed_marker_write_rolls_back_new_item(cache, fake_keychain):
    cache.parent.touch()
    with pytest.raises(OSError):
        token_store.save_tokens(cache, {"finam": "dummy"})
    assert not fake_keychain


def test_mac_separate_stores_do_not_collide(cache, fake_keychain):
    other = cache.with_name("other.dat")
    token_store.save_tokens(cache, {"tbank": "one"})
    token_store.save_tokens(other, {"tbank": "two"})
    assert len(fake_keychain) == 2
    token_store.save_tokens(cache, {})
    assert token_store.load_tokens(other) == {"tbank": "two"}
