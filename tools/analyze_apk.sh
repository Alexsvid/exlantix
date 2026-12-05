#!/usr/bin/env bash
# Разбор APK официального приложения ESTEO.
#
# Использование:
#   tools/analyze_apk.sh [путь к apk]
#
# По умолчанию берёт apk/esteo.apk. Результат складывает в apk/:
#   apk/manifest.txt   — сводка AndroidManifest
#   apk/apktool/       — ресурсы, smali, AndroidManifest.xml
#   apk/jadx/          — Java-декомпиляция
#   apk/findings.txt   — все интересные строки (хосты, ключи, oauth)
#
# Требуется Java 17+ и curl. jadx/apktool скачиваются автоматически.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APK="${1:-$ROOT/apk/esteo.apk}"
OUT="$ROOT/apk"
TOOLS="${APKTOOLS:-$HOME/.cache/exlantix-apktools}"

if [[ ! -f "$APK" ]]; then
  echo "Нет файла: $APK" >&2
  echo "Положите APK в $OUT/esteo.apk или передайте путь аргументом." >&2
  exit 1
fi

mkdir -p "$TOOLS"
if [[ ! -x "$TOOLS/jadx/bin/jadx" ]]; then
  echo "== Скачиваю jadx =="
  url=$(curl -s https://api.github.com/repos/skylot/jadx/releases/latest \
    | grep -o '"browser_download_url": *"[^"]*jadx-[0-9.]*\.zip"' | head -1 \
    | sed 's/.*"\(https[^"]*\)"/\1/')
  curl -sL "$url" -o "$TOOLS/jadx.zip"
  unzip -q -o "$TOOLS/jadx.zip" -d "$TOOLS/jadx"
fi
if [[ ! -f "$TOOLS/apktool.jar" ]]; then
  echo "== Скачиваю apktool =="
  url=$(curl -s https://api.github.com/repos/iBotPeaches/Apktool/releases/latest \
    | grep -o '"browser_download_url": *"[^"]*apktool_[0-9.]*\.jar"' | head -1 \
    | sed 's/.*"\(https[^"]*\)"/\1/')
  curl -sL "$url" -o "$TOOLS/apktool.jar"
fi

echo "== apktool: ресурсы и манифест =="
rm -rf "$OUT/apktool"
java -jar "$TOOLS/apktool.jar" d -f "$APK" -o "$OUT/apktool" >/dev/null

echo "== jadx: Java-код =="
rm -rf "$OUT/jadx"
"$TOOLS/jadx/bin/jadx" -d "$OUT/jadx" --no-res --no-imports "$APK" >/dev/null 2>&1 || \
  "$TOOLS/jadx/bin/jadx" -d "$OUT/jadx" --no-res --no-imports "$APK"

echo "== Сводка манифеста =="
{
  grep -E 'package=|versionName|versionCode|minSdkVersion|targetSdkVersion|android:name="[^"]*(Application|Activity|Service|Receiver)' \
    "$OUT/apktool/AndroidManifest.xml" | sed 's/^ *//'
  echo
  echo "--- permissions ---"
  grep -o 'android:name="android.permission[^"]*"' "$OUT/apktool/AndroidManifest.xml" | sort -u
} > "$OUT/manifest.txt"

echo "== Поиск интересных строк =="
{
  echo "### HTTPS-хосты"
  grep -rhoE 'https?://[a-zA-Z0-9._~:/?#@!$&*+,;=%-]+' "$OUT/jadx/sources" "$OUT/apktool/res/values" 2>/dev/null \
    | sed -E 's#(https?://[^/]+).*#\1#' | sort | uniq -c | sort -rn | head -80
  echo
  echo "### esteo / onives / kodix"
  grep -rniE 'esteo|onives|kodix' "$OUT/jadx/sources" "$OUT/apktool/res/values" 2>/dev/null \
    | grep -vE '\.(png|jpg|webp):' | head -120
  echo
  echo "### oauth / client_id / scopes"
  grep -rniE 'client_id|clientId|client_secret|redirect_uri|redirectUri|scope|oauth|openid' \
    "$OUT/jadx/sources" "$OUT/apktool/res/values" 2>/dev/null \
    | grep -iE 'esteo|onives|kodix|https?://|scope' | head -120
  echo
  echo "### api-пути"
  grep -rhoE '"/[a-zA-Z0-9_./{}-]{3,}"' "$OUT/jadx/sources" 2>/dev/null \
    | sort -u | head -200
  echo
  echo "### возможные ключи/секреты"
  grep -rniE '(api[_-]?key|secret|token|sign|hmac|bearer)["'"'"' :=]+[A-Za-z0-9+/=_-]{12,}' \
    "$OUT/jadx/sources" 2>/dev/null | head -80
} > "$OUT/findings.txt"

echo
echo "Готово:"
echo "  $OUT/manifest.txt"
echo "  $OUT/findings.txt"
echo "  $OUT/apktool/  (ресурсы, smali)"
echo "  $OUT/jadx/     (Java)"
