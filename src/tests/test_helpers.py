"""Test pysma helpers file."""

from dataclasses import asdict

import pytest

from pysma.helpers import DeviceInfo, ensure_string, load_l10n, version_int_to_string


def test_version_int_to_string() -> None:
    """Ensure version_int_to_string returns correct values."""
    assert version_int_to_string(4294967294) == "ff.ff.255."
    assert version_int_to_string(51387396) == "3.10.28.R"
    assert version_int_to_string(1) == "0.0.0.E"
    assert version_int_to_string(0) == ""
    assert version_int_to_string(None) == ""  # type: ignore[arg-type]


def test_devtype() -> None:
    """Test DeviceInfo."""
    res = DeviceInfo(
        serial="123456789",
        name="SMA Device",
        type=ensure_string(None),
        manufacturer="SMA",
        sw_version="1.0.0",
    )
    assert asdict(res) == {
        "serial": "123456789",
        "name": "SMA Device",
        "type": "",
        "manufacturer": "SMA",
        "sw_version": "1.0.0",
    }

    res = DeviceInfo(sw_version="1")

    assert asdict(res) == {
        "serial": "9999999999",
        "name": "SMA Device",
        "type": "",
        "manufacturer": "SMA",
        "sw_version": "1",
    }


def test_load_l10n() -> None:
    """Test loading a packaged language."""
    assert load_l10n("de-DE") != load_l10n("en-US")


def test_load_l10n_unknown_language(caplog: pytest.LogCaptureFixture) -> None:
    """Test an unknown language falls back to en-US."""
    assert load_l10n("xx-XX") == load_l10n("en-US")
    assert "Language 'xx-XX' not found in package" in caplog.text
