import json
import stat
import time

from exlantix.config import Settings


def test_save_and_load_roundtrip(tmp_path) -> None:
    path = tmp_path / "config.json"
    settings = Settings(vin="VIN123", telematics_token="tok", account_id="42")
    settings.save(path)

    loaded = Settings.load(path)
    assert loaded.vin == "VIN123"
    assert loaded.telematics_token == "tok"
    assert loaded.account_id == "42"


def test_saved_file_is_private(tmp_path) -> None:
    path = tmp_path / "config.json"
    Settings().save(path)
    mode = stat.S_IMODE(path.stat().st_mode)
    assert mode == 0o600


def test_telematics_expired_rules() -> None:
    assert Settings().telematics_expired() is True
    valid = Settings(telematics_token="tok", telematics_expires_at=time.time() + 90 * 86400)
    assert valid.telematics_expired() is False
    # Обновляем заранее — за месяц до истечения.
    soon = Settings(telematics_token="tok", telematics_expires_at=time.time() + 10 * 86400)
    assert soon.telematics_expired() is True


def test_redacted_hides_secrets() -> None:
    data = Settings(access_token="abcdefghijklmnop", telematics_token="qrstuvwxyz").redacted()
    assert "…" in data["access_token"]
    assert "…" in data["telematics_token"]
    assert data["access_token"] != "abcdefghijklmnop"


def test_env_override(tmp_path, monkeypatch) -> None:
    path = tmp_path / "config.json"
    path.write_text(json.dumps({"vin": "OLD"}), encoding="utf-8")
    monkeypatch.setenv("EXLANTIX_VIN", "NEW")
    monkeypatch.setenv("EXLANTIX_BATTERY_CAPACITY_KWH", "82")
    loaded = Settings.load(path)
    assert loaded.vin == "NEW"
    assert loaded.battery_capacity_kwh == 82.0
