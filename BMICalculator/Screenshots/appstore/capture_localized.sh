#!/bin/bash
# Capture the raw App Store screenshots in each listing language, on one simulator.
#
#   ./capture_localized.sh <simulator udid> <iphone|ipad> [locale ...]
#
# Locales default to es-MX es-ES pt-BR fr-FR (en-US also works, for checking).
# Writes localized/raw/<iphone|ipad>/<locale>/{1-calc,2-muscle,3-history,4-settings,5-dark}.png
# next to this script; frame_shots.py then adds the captions.
#
# Needs a Debug build of the app installed on that simulator: the screenshot harness
# (App/ScreenshotHarness.swift) is compiled out of Release. The language and region come
# from the system's own -AppleLanguages and -AppleLocale launch arguments, so the app's
# numbers, dates and units read the way that region writes them (23.0 in Mexico, 23,0 in
# Spain, Brazil and France).
#
# The same body in every language, metric, Standard (WHO/CDC) cutoffs, 1.77 m:
#   1-calc      72 kg, BMI 23.0 (healthy weight)
#   2-muscle    87 kg, BMI 27.8, scrolled to the "Muscle counts as weight" note
#   3-history   the seeded year of entries, 30-day chart
#   4-settings  units, standard, Apple Health
#   5-dark      1-calc in dark mode
set -euo pipefail

usage="usage: $0 <simulator udid> <iphone|ipad> [locale ...]"
UDID="${1:?$usage}"
DEVICE="${2:?$usage}"
shift 2
case "$DEVICE" in iphone|ipad) ;; *) echo "$usage" >&2; exit 2 ;; esac
if [ $# -gt 0 ]; then LOCALES=("$@"); else LOCALES=(es-MX es-ES pt-BR fr-FR); fi

BUNDLE=com.jdr.BMI
READY=com.jdr.BMI.screenshot.ready
HERE="$(cd "$(dirname "$0")" && pwd)"
COMMON=(-SeedScreenshots 1 -app.hasOnboarded YES -app.unitSystem metric -app.healthStandard standard
        -app.lastHeightMeters "<real>1.77</real>")

# -AppleLanguages and -AppleLocale for each App Store locale.
apple_language() {
  case "$1" in
    es-MX) echo "(es-MX)" ;; es-ES) echo "(es-ES)" ;; pt-BR) echo "(pt-BR)" ;;
    fr-FR) echo "(fr-FR)" ;; en-US) echo "(en-US)" ;; *) return 1 ;;
  esac
}
apple_locale() { echo "${1/-/_}"; }

for locale in "${LOCALES[@]}"; do
  apple_language "$locale" >/dev/null || { echo "unknown locale $locale (es-MX, es-ES, pt-BR, fr-FR, en-US)" >&2; exit 2; }
done

xcrun simctl bootstatus "$UDID" -b >/dev/null
xcrun simctl get_app_container "$UDID" "$BUNDLE" >/dev/null 2>&1 || {
  echo "$BUNDLE isn't installed on $UDID: install a Debug build first (see growth/drafts/A2-ship-2.1.2.md)." >&2; exit 1; }
xcrun simctl status_bar "$UDID" override --time "9:41" --dataNetwork wifi --wifiBars 3 \
  --cellularBars 4 --batteryState discharging --batteryLevel 100
xcrun simctl ui "$UDID" appearance light

# Waits (up to 45 s) for the app to say the requested state is on screen.
wait_ready() {
  local waiter=$1 waited=0
  while kill -0 "$waiter" 2>/dev/null; do
    if [ "$waited" -ge 45 ]; then
      kill "$waiter" 2>/dev/null || true
      echo "  timed out waiting for $READY" >&2
      return 1
    fi
    sleep 1
    waited=$((waited + 1))
  done
}

# shot <locale> <name> [launch arguments...]
shot() {
  local locale=$1 name=$2
  shift 2
  local out="$HERE/localized/raw/$DEVICE/$locale/$name.png"
  mkdir -p "$(dirname "$out")"
  xcrun simctl terminate "$UDID" "$BUNDLE" 2>/dev/null || true
  sleep 1
  xcrun simctl spawn "$UDID" notifyutil -1 "$READY" >/dev/null 2>&1 &
  local waiter=$!
  sleep 1
  xcrun simctl launch "$UDID" "$BUNDLE" \
    -AppleLanguages "$(apple_language "$locale")" -AppleLocale "$(apple_locale "$locale")" \
    "${COMMON[@]}" "$@" >/dev/null
  wait_ready "$waiter"
  sleep 1  # let the last animation settle
  xcrun simctl io "$UDID" screenshot --type=png "$out" >/dev/null 2>&1
  echo "  $out"
}

for locale in "${LOCALES[@]}"; do
  echo "$locale ($DEVICE)"
  shot "$locale" 1-calc -app.lastWeightKilograms "<real>72</real>" -screenshotCalculate 1
  shot "$locale" 2-muscle -app.lastWeightKilograms "<real>87</real>" -screenshotCalculate 1 -screenshotScroll bottom
  shot "$locale" 3-history -app.lastWeightKilograms "<real>72</real>" -screenshotTab history -screenshotRange 30D
  shot "$locale" 4-settings -app.lastWeightKilograms "<real>72</real>" -screenshotTab settings
  xcrun simctl ui "$UDID" appearance dark
  shot "$locale" 5-dark -app.lastWeightKilograms "<real>72</real>" -screenshotCalculate 1
  xcrun simctl ui "$UDID" appearance light
done

xcrun simctl terminate "$UDID" "$BUNDLE" 2>/dev/null || true
xcrun simctl status_bar "$UDID" clear
echo "Done. Next: python3 frame_shots.py --device $DEVICE ${LOCALES[*]}"
