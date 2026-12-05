"""CLI самостоятельного приложения EXLANTIX (облако ESTEO)."""

from __future__ import annotations

import argparse
import asyncio
import getpass
import json
import logging
import sys
import time
from dataclasses import fields
from pathlib import Path
from typing import Any

from .api import (
    EsteoApi,
    vehicle_model,
    vehicle_name,
    vehicle_vin,
)
from .config import Settings
from .constants import VERSION
from .errors import (
    ApiError,
    AuthError,
    ConnectionError as ExlantixConnectionError,
    ExlantixError,
)
from .output import print_json, print_status, print_vehicles
from .telemetry import from_raw
from .util import find_value

_LOGGER = logging.getLogger("exlantix")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="exlantix",
        description="Мониторинг Exlantix ET через облако приложения ESTEO.",
    )
    parser.add_argument(
        "-c",
        "--config",
        type=Path,
        help="путь к config.json (по умолчанию ~/.config/exlantix/config.json)",
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="подробный лог")
    parser.add_argument("--version", action="version", version=f"exlantix {VERSION}")

    sub = parser.add_subparsers(dest="command", required=True)

    config_parser = sub.add_parser("config", help="показать/изменить настройки")
    config_sub = config_parser.add_subparsers(dest="config_command", required=True)
    config_sub.add_parser("show", help="показать настройки (секреты скрыты)")
    config_sub.add_parser("path", help="показать путь к конфигу")
    set_parser = config_sub.add_parser("set", help="изменить ключ: config set key value")
    set_parser.add_argument("key")
    set_parser.add_argument("value")

    auth = sub.add_parser("auth", help="авторизация ESTEO")
    auth_sub = auth.add_subparsers(dest="auth_command", required=True)

    login = auth_sub.add_parser("login", help="вход по телефону и паролю")
    login.add_argument(
        "--phone",
        help="номер в любом виде: +79991234567, 89991234567, +7 (999) 123-45-67",
    )
    login.add_argument("--password", help="пароль (иначе будет запрошен скрыто)")
    login.add_argument(
        "--no-verify", action="store_true", help="не проверять токен запросом"
    )
    login.add_argument(
        "--web",
        action="store_true",
        help="резервный вход через HTML-форму (по умолчанию — как в приложении)",
    )

    token = auth_sub.add_parser("token", help="сохранить access/refresh token вручную")
    token.add_argument("--access", required=True)
    token.add_argument("--refresh", default="")
    token.add_argument("--expires-in", type=int, default=0, help="секунды до истечения")
    token.add_argument(
        "--no-verify", action="store_true", help="не проверять токен запросом"
    )

    auth_sub.add_parser("refresh", help="обновить access token")
    auth_sub.add_parser("logout", help="удалить токены из конфига")

    vehicles = sub.add_parser("vehicles", help="список автомобилей")
    vehicles.add_argument("--json", action="store_true")

    status = sub.add_parser("status", help="однократный опрос статуса")
    status.add_argument("--vin", help="VIN (по умолчанию первый/из конфига)")
    status.add_argument("--json", action="store_true", help="вывести JSON")
    status.add_argument("--raw", action="store_true", help="вывести сырой ответ Chery TSP")
    status.add_argument(
        "--no-location", action="store_true", help="не запрашивать GPS (резерв)"
    )

    watch = sub.add_parser("watch", help="опрос в цикле")
    watch.add_argument("--vin")
    watch.add_argument("--interval", type=int, help="секунды между опросами")
    watch.add_argument("--json", action="store_true", help="NDJSON, одна строка на опрос")
    watch.add_argument("--count", type=int, help="остановиться после N опросов")
    watch.add_argument("--no-location", action="store_true")

    mqtt = sub.add_parser("mqtt", help="публиковать статус в MQTT")
    mqtt.add_argument("--vin")
    mqtt.add_argument("--interval", type=int)
    mqtt.add_argument("--count", type=int)

    raw = sub.add_parser("raw", help="сырой запрос к BFF")
    raw.add_argument("method", help="GET/POST/PUT/DELETE")
    raw.add_argument("path", help="например /telematics/v1/chery/vehicle")
    raw.add_argument("--body", help="JSON-тело")
    raw.add_argument("--param", action="append", default=[], help="query: key=value")
    raw.add_argument("--base-url", help="переопределить хост")

    account = sub.add_parser("account", help="телематический аккаунт ESTEO")
    account.add_argument("--json", action="store_true")
    account_sub = account.add_subparsers(dest="account_command")
    account_login = account_sub.add_parser(
        "login", help="получить телематический токен TSP (POST /account/login)"
    )
    account_login.add_argument(
        "--token",
        help="значение token (по умолчанию текущий access_token ESTEO)",
    )
    account_sub.add_parser("logout", help="отвязать телематический аккаунт")

    sub.add_parser("doctor", help="диагностика конфига и связи")

    return parser


def _settings(args: argparse.Namespace) -> Settings:
    return Settings.load(args.config)


def _save_settings(settings: Settings, args: argparse.Namespace) -> None:
    settings.save(args.config)


def _require_tokens(settings: Settings) -> None:
    if not settings.access_token and not settings.refresh_token:
        raise SystemExit(
            "Нет токена. Выполните:\n"
            "  exlantix auth login --phone +7...\n"
            "или\n"
            "  exlantix auth token --access <token> --refresh <token>"
        )


def _params(items: list[str]) -> dict[str, str]:
    result: dict[str, str] = {}
    for item in items:
        key, _, value = item.partition("=")
        if key:
            result[key] = value
    return result


async def _select_vehicle(
    api: EsteoApi, settings: Settings, requested: str | None
) -> tuple[str, dict[str, Any], list[dict[str, Any]]]:
    vehicles = await api.get_vehicles()
    if not vehicles:
        raise SystemExit("В аккаунте нет привязанных автомобилей (BFF вернул пусто).")
    wanted = requested or settings.vin
    if wanted:
        for vehicle in vehicles:
            vin = vehicle_vin(vehicle)
            if vin == wanted or vin.endswith(wanted):
                return vin, vehicle, vehicles
        raise SystemExit(
            f"VIN {wanted} не найден. Доступные: "
            + ", ".join(vehicle_vin(v) or "?" for v in vehicles)
        )
    vehicle = vehicles[0]
    vin = vehicle_vin(vehicle)
    if not vin:
        raise SystemExit("Сервер не вернул VIN.")
    return vin, vehicle, vehicles


async def _fetch(
    api: EsteoApi,
    settings: Settings,
    vin: str,
    no_location: bool,
    vehicle: dict[str, Any] | None = None,
) -> tuple[Any, dict[str, Any]]:
    raw_data, source = await api.get_status(vin, include_location=not no_location)
    if not raw_data:
        raise SystemExit("Пустой ответ TSP. Проверьте: exlantix doctor")
    telemetry = from_raw(
        vin,
        raw_data,
        source=source,
        name=vehicle_name(vehicle) if vehicle else None,
        model=vehicle_model(vehicle) if vehicle else None,
        capacity_kwh=settings.battery_capacity_kwh,
    )
    return telemetry, raw_data


async def cmd_config(args: argparse.Namespace) -> int:
    settings = _settings(args)
    if args.config_command == "show":
        print(json.dumps(settings.redacted(), ensure_ascii=False, indent=2))
    elif args.config_command == "path":
        print(Settings.path() if args.config is None else args.config)
    elif args.config_command == "set":
        known = {field.name: field.type for field in fields(Settings)}
        if args.key not in known:
            raise SystemExit(
                "Неизвестный ключ. Доступны: " + ", ".join(sorted(known))
            )
        value: Any = args.value
        field_type = str(known[args.key])
        if "int" in field_type:
            value = int(args.value)
        elif "float" in field_type:
            value = float(args.value)
        elif "bool" in field_type:
            value = args.value.lower() in {"1", "true", "yes", "on"}
        settings.update({args.key: value})
        _save_settings(settings, args)
        print(f"Сохранено: {args.key} = {value}")
    return 0


async def cmd_auth(args: argparse.Namespace) -> int:
    settings = _settings(args)
    async with EsteoApi(settings) as api:
        if args.auth_command == "login":
            phone = args.phone or settings.phone
            if not phone:
                phone = input("Телефон (+7...): ").strip()
            password = args.password or getpass.getpass("Пароль ESTEO: ")
            if not phone or not password:
                raise SystemExit("Нужны телефон и пароль.")
            await api.login(phone, password, web=args.web)
            settings.phone = phone
            if not args.no_verify:
                try:
                    await api.ensure_telematics_token(force=True)
                    print(
                        "Телематический токен получен, действует до "
                        f"{_fmt_time(settings.telematics_expires_at)}"
                    )
                except ExlantixError as exc:
                    print(f"Телематический токен не получен: {exc}")
            _save_tokens(api.settings, args)
            print("Вход выполнен, токены сохранены.")
            print(f"Действует до: {_fmt_time(settings.expires_at)}")
            if not args.no_verify:
                vehicles = await api.get_vehicles()
                print(f"Доступно автомобилей: {len(vehicles)}")
                for vehicle in vehicles:
                    print(f"  {vehicle_vin(vehicle)}  {vehicle_name(vehicle) or ''}")
                if vehicles and not settings.vin:
                    settings.vin = vehicle_vin(vehicles[0])
                    _save_settings(settings, args)
                    print(f"VIN сохранён: {settings.vin}")
        elif args.auth_command == "token":
            settings.access_token = args.access
            settings.refresh_token = args.refresh
            settings.expires_at = (
                time.time() + args.expires_in if args.expires_in else 0.0
            )
            _save_tokens(settings, args)
            if not args.no_verify:
                vehicles = await api.get_vehicles()
                print(f"Токен проверен, автомобилей: {len(vehicles)}")
            print("Токены сохранены.")
        elif args.auth_command == "refresh":
            _require_tokens(settings)
            await api.refresh()
            _save_tokens(api.settings, args)
            print(f"Access token обновлён, действует до {_fmt_time(settings.expires_at)}.")
        elif args.auth_command == "logout":
            settings.access_token = ""
            settings.refresh_token = ""
            settings.expires_at = 0.0
            settings.telematics_token = ""
            settings.telematics_expires_at = 0.0
            settings.account_id = ""
            _save_settings(settings, args)
            print("Токены удалены из конфига.")
    return 0


def _save_tokens(settings: Settings, args: argparse.Namespace) -> None:
    settings.save(args.config)


async def cmd_vehicles(args: argparse.Namespace) -> int:
    settings = _settings(args)
    _require_tokens(settings)
    async with EsteoApi(settings) as api:
        vehicles = await api.get_vehicles()
        if args.json:
            print(json.dumps(vehicles, ensure_ascii=False, indent=2))
        else:
            print_vehicles(vehicles)
    return 0


async def cmd_status(args: argparse.Namespace) -> int:
    settings = _settings(args)
    _require_tokens(settings)
    async with EsteoApi(settings) as api:
        vin, vehicle, _ = await _select_vehicle(api, settings, args.vin)
        telemetry, raw_data = await _fetch(
            api, settings, vin, args.no_location, vehicle
        )
        _save_settings(settings, args)
        if args.raw:
            print(json.dumps(raw_data, ensure_ascii=False, indent=2))
        elif args.json:
            print_json(telemetry)
        else:
            print_status(telemetry)
    return 0


async def cmd_watch(args: argparse.Namespace) -> int:
    settings = _settings(args)
    _require_tokens(settings)
    interval = args.interval or settings.scan_interval
    async with EsteoApi(settings) as api:
        vin, vehicle, _ = await _select_vehicle(api, settings, args.vin)
        count = 0
        saved = False
        while True:
            try:
                telemetry, _ = await _fetch(
                    api, settings, vin, args.no_location, vehicle
                )
            except ExlantixError as exc:
                _LOGGER.error("Опрос не удался: %s", exc)
            else:
                if not saved:
                    _save_settings(settings, args)
                    saved = True
                if args.json:
                    print(
                        json.dumps(
                            {"ts": telemetry.updated_at, "vehicle": telemetry.to_dict()},
                            ensure_ascii=False,
                        ),
                        flush=True,
                    )
                else:
                    print("\033[2J\033[H", end="")
                    print_status(telemetry)
            count += 1
            if args.count and count >= args.count:
                return 0
            await asyncio.sleep(max(5, interval))


async def cmd_mqtt(args: argparse.Namespace) -> int:
    from .mqtt import MqttPublisher

    settings = _settings(args)
    _require_tokens(settings)
    interval = args.interval or settings.scan_interval
    publisher = MqttPublisher(settings)
    async with EsteoApi(settings) as api:
        vin, vehicle, _ = await _select_vehicle(api, settings, args.vin)
        publisher.connect()
        count = 0
        saved = False
        try:
            while True:
                try:
                    telemetry, _ = await _fetch(
                        api, settings, vin, False, vehicle
                    )
                    if not saved:
                        _save_settings(settings, args)
                        saved = True
                    publisher.publish(telemetry)
                    _LOGGER.info(
                        "Опубликовано: %s (заряд %s%%)",
                        publisher.topic(vin),
                        telemetry.battery_percent,
                    )
                except ExlantixError as exc:
                    _LOGGER.error("Опрос не удался: %s", exc)
                count += 1
                if args.count and count >= args.count:
                    return 0
                await asyncio.sleep(max(5, interval))
        finally:
            publisher.disconnect()


async def cmd_raw(args: argparse.Namespace) -> int:
    settings = _settings(args)
    _require_tokens(settings)
    body = json.loads(args.body) if args.body else None
    async with EsteoApi(settings) as api:
        result = await api.raw_request(
            args.method,
            args.path,
            base_url=args.base_url,
            body=body,
            params=_params(args.param),
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


async def cmd_account(args: argparse.Namespace) -> int:
    settings = _settings(args)
    _require_tokens(settings)
    async with EsteoApi(settings) as api:
        if args.account_command == "login":
            if not args.token:
                await api.ensure_telematics_token(force=True)
                _save_settings(settings, args)
                print(
                    "Телематический токен получен, действует до "
                    f"{_fmt_time(settings.telematics_expires_at)}"
                )
                print(f"аккаунт TSP: {settings.account_id or '(не задан)'}")
                return 0
            result = await api.account_login({"token": args.token})
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0
        if args.account_command == "logout":
            result = await api.account_logout()
            settings.telematics_token = ""
            settings.telematics_expires_at = 0.0
            settings.account_id = ""
            _save_settings(settings, args)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0

        result = await api.get_account()
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            for key, value in result.items():
                if isinstance(value, (dict, list)):
                    value = json.dumps(value, ensure_ascii=False)
                print(f"{key}: {value}")
    return 0


async def cmd_doctor(args: argparse.Namespace) -> int:
    settings = _settings(args)
    config_path = Settings.path() if args.config is None else args.config
    print(f"Конфиг: {config_path}")
    print(f"Существует: {config_path.exists()}")
    print(f"BFF: {settings.base_url}")
    print(f"IdP: {settings.idp_url}")
    print(f"client_id: {settings.client_id}")
    print(f"VIN: {settings.vin or '(не задан)'}")
    print(f"токен: {'есть' if settings.access_token else 'нет'}")
    print(f"refresh: {'есть' if settings.refresh_token else 'нет'}")
    print(f"истекает: {_fmt_time(settings.expires_at)}")
    print(
        "телематика: "
        + ("есть" if settings.telematics_token else "нет")
        + (
            f", до {_fmt_time(settings.telematics_expires_at)}"
            if settings.telematics_token and settings.telematics_expires_at
            else ""
        )
    )
    print(f"аккаунт TSP: {settings.account_id or '(не задан)'}")
    print(f"TSP: {settings.tsp_base_url}")
    print(f"ёмкость батареи: {settings.battery_capacity_kwh or '(не задана)'}")
    if not settings.access_token and not settings.refresh_token:
        return 1
    async with EsteoApi(settings) as api:
        try:
            vehicles = await api.get_vehicles()
            print(f"vehicle: {len(vehicles)} авто")
            for vehicle in vehicles:
                print(
                    "  ",
                    vehicle_vin(vehicle) or "?",
                    vehicle_name(vehicle)
                    or find_value(vehicle, "vehicleModel", "modelName", "model")
                    or "",
                )
            if vehicles:
                print(f"полей в первом авто: {len(vehicles[0])}")
                vin = vehicle_vin(vehicles[0])
                if vin:
                    try:
                        state = await api.get_realtime(vin)
                        print(f"TSP real-time: {len(state)} полей")
                        print(
                            "  заряд: "
                            f"{find_value(state, 'dumpEnergy', 'soc') or '?'}%"
                            ", онлайн: "
                            f"{find_value(state, 'onlineStatus') or '?'}"
                        )
                    except (AuthError, ApiError, ExlantixConnectionError) as exc:
                        print(f"TSP real-time: ошибка — {exc}")
                        return 1
        except AuthError as exc:
            print(f"vehicle: авторизация — {exc}")
            return 1
        except (ApiError, ExlantixConnectionError) as exc:
            print(f"vehicle: ошибка — {exc}")
            return 1
    return 0


def _fmt_time(timestamp: float) -> str:
    if not timestamp:
        return "неизвестно"
    return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(timestamp))


async def run(args: argparse.Namespace) -> int:
    handlers = {
        "config": cmd_config,
        "auth": cmd_auth,
        "vehicles": cmd_vehicles,
        "status": cmd_status,
        "watch": cmd_watch,
        "mqtt": cmd_mqtt,
        "raw": cmd_raw,
        "account": cmd_account,
        "doctor": cmd_doctor,
    }
    return await handlers[args.command](args)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    logging.getLogger("aiohttp").setLevel(logging.WARNING)
    try:
        return asyncio.run(run(args))
    except KeyboardInterrupt:
        print("\nОстановлено.")
        return 130
    except (AuthError, ApiError, ExlantixConnectionError, ExlantixError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
