from datetime import datetime, timezone
from decimal import Decimal

import pytest

from trade_exporter import token_store
from trade_exporter.domain.models import Fill, Side

UTC = timezone.utc


def make_fill(
    hour: int,
    side: Side,
    price: str,
    qty: int = 1,
    commission: str = "0",
    ticker: str = "TEST",
    instrument_id: str = "uid-test",
):
    return Fill(
        executed_at=datetime(2026, 9, 11, hour, tzinfo=UTC),
        instrument_id=instrument_id,
        ticker=ticker,
        instrument_type="share",
        side=side,
        quantity=qty,
        pnl_price=Decimal(price),
        display_price=Decimal(price),
        commission=Decimal(commission),
        currency="rub",
    )


# Isolate GUI and storage tests even when run on a developer's Mac.
@pytest.fixture(autouse=True)
def fake_keychain(monkeypatch):
    entries = {}

    def keychain(action, account, data=b""):
        if action == "save":
            entries[account] = data
        elif action == "load":
            if account not in entries:
                raise OSError("Keychain item missing")
            return entries[account]
        elif action == "delete":
            entries.pop(account, None)
        else:
            raise AssertionError(action)

    monkeypatch.setattr(token_store, "_mac_keychain", keychain)
    return entries
