#!/usr/bin/env bash
# Baut die APK ohne Gradle: javac -> dx/d8 -> aapt -> zipalign -> apksigner.
# Aufruf: ANDROID_PLATFORM_JAR=…/android.jar ./build-apk.sh [Ausgabe.apk]
set -euo pipefail
cd "$(dirname "$0")"
: "${ANDROID_PLATFORM_JAR:?Pfad zur android.jar ab API 34 angeben}"
VERSION_CODE="${VERSION_CODE:-10}"
VERSION_NAME="${VERSION_NAME:-1.9}"
KEYSTORE="${APK_KEYSTORE:?Pfad zum Signierschlüssel lesebuch-test-signatur.p12 angeben}"
output="${1:-../Muensterlaender-Lesebuch-$VERSION_NAME.apk}"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
source="app/src/main"
mkdir -p "$work/classes" "$work/dex"
javac --release 8 -classpath "$ANDROID_PLATFORM_JAR" -d "$work/classes" "$source"/java/de/muensterland/lesebuch/*.java 2>&1 | grep -v "warning: \[options\]" || true
(cd "$work/classes" && zip -qr "$work/classes.jar" .)
if command -v d8 >/dev/null; then d8 --min-api 26 --lib "$ANDROID_PLATFORM_JAR" --output "$work/dex" "$work/classes.jar"
else dalvik-exchange --dex --min-sdk-version=26 --output="$work/dex/classes.dex" "$work/classes.jar"; fi
sed 's#<manifest #<manifest package="de.muensterland.lesebuch.weihnachten" #' "$source/AndroidManifest.xml" > "$work/AndroidManifest.xml"
aapt package -f -M "$work/AndroidManifest.xml" -S "$source/res" -A "$source/assets" -I "$ANDROID_PLATFORM_JAR" \
  --min-sdk-version 26 --target-sdk-version 34 --version-code "$VERSION_CODE" --version-name "$VERSION_NAME" -F "$work/unsigned.apk"
(cd "$work/dex" && aapt add "$work/unsigned.apk" classes.dex >/dev/null)
zipalign -f -p 4 "$work/unsigned.apk" "$work/aligned.apk"
apksigner sign --ks "$KEYSTORE" --ks-pass pass:android --ks-key-alias androiddebugkey --out "$output" "$work/aligned.apk"
apksigner verify --print-certs "$output" | grep -i "SHA-256"
