#!/usr/bin/env bash
# Сбор обезличенной диагностики ESTEO.
#
# Запускать ПОСЛЕ `exlantix auth login`. Секреты не сохраняются на диск:
# вывод команды пропускается через tools/sanitize.py и только потом пишется
# в captures/safe/. Эти файлы можно показывать/пересылать.
#
# Использование:
#   tools/collect.sh                 # базовый набор
#   tools/collect.sh --with-login    # плюс POST /telematics/v1/chery/account/login
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PY="$ROOT/.venv/bin/python"
OUT="$ROOT/captures/safe"
mkdir -p "$OUT"
chmod 700 "$ROOT/captures" "$OUT" 2>/dev/null || true

run() {
  local name="$1"
  shift
  local out="$OUT/$name.txt"
  local output rc

  output=$("$@" 2>&1) && rc=0 || rc=$?
  printf '%s\n' "$output" | "$PY" "$ROOT/tools/sanitize.py" >"$out"

  if [[ $rc -ne 0 ]]; then
    echo "== $name: ОШИБКА (код $rc) =="
    cat "$out"
    return 1
  fi
  echo "== $name =="
  cat "$out"
  return 0
}

echo "Конфиг: $("$PY" -m exlantix config path)"
echo

run doctor "$PY" -m exlantix doctor
run account "$PY" -m exlantix account --json
run account_raw "$PY" -m exlantix raw GET /telematics/v1/chery/account
run vehicles "$PY" -m exlantix vehicles --json
run vehicle_raw "$PY" -m exlantix raw GET /telematics/v1/chery/vehicle
run user_cars "$PY" -m exlantix raw GET /users/v1/cars --param take=50
run profile "$PY" -m exlantix raw GET /users/v1/profile

if [[ "${1:-}" == "--with-login" ]]; then
  run account_login "$PY" -m exlantix account login
fi

echo
echo "Готово. Обезличенные файлы: $OUT"
