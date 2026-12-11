#!/usr/bin/env bash
# ADIM 52 release gate: privacy manifests, background modes, export template, lproj paths in golden pbxproj.
# Also verifies IPA CFBundleIdentifier values when invoked as --verify-ipa <ipa> <flavor>.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

fail() {
  echo "check-release-adim52: FAIL: $*" >&2
  exit 1
}

flavor_xcconfig() {
  case "$1" in
    demo) echo "Config/Release-Demo.xcconfig" ;;
    staging) echo "Config/Release-Staging.xcconfig" ;;
    prod) echo "Config/Release-Prod.xcconfig" ;;
    *) fail "unknown flavor $1 (demo|staging|prod)" ;;
  esac
}

xcconfig_value() {
  local key=$1
  local file=$2
  local line
  line="$(grep -E "^[[:space:]]*${key}[[:space:]]*=" "$file" | tail -n 1 || true)"
  [[ -n "$line" ]] || fail "missing ${key} in ${file}"
  echo "${line#*=}" | sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//'
}

# Verify every app/appex CFBundleIdentifier inside an IPA against the flavor xcconfig.
verify_ipa_bundle_ids() {
  local ipa=$1
  local flavor=$2
  local xcconfig expected_ios expected_watch expected_widgets expected_ios_widget
  [[ -f "$ipa" ]] || fail "IPA not found: $ipa"
  xcconfig="$(flavor_xcconfig "$flavor")"
  expected_ios="$(xcconfig_value PRODUCT_BUNDLE_IDENTIFIER "$xcconfig")"
  expected_watch="$(xcconfig_value SOSMESH_BUNDLE_ID_WATCH "$xcconfig")"
  expected_widgets="$(xcconfig_value SOSMESH_BUNDLE_ID_WIDGETS "$xcconfig")"
  expected_ios_widget="$(xcconfig_value SOSMESH_BUNDLE_ID_IOS_WIDGET "$xcconfig")"
  python3 - "$ipa" "$expected_ios" "$expected_watch" "$expected_widgets" "$expected_ios_widget" <<'PY'
import plistlib
import sys
import tempfile
import zipfile
from pathlib import Path

ipa = Path(sys.argv[1])
expected = {
    "Payload/SOSMesh.app": sys.argv[2],
    "Payload/SOSMesh.app/PlugIns/SOSWidget.appex": sys.argv[5],
    "Payload/SOSMesh.app/Watch/SOSMeshWatch.app": sys.argv[3],
    "Payload/SOSMesh.app/Watch/SOSMeshWatch.app/PlugIns/SOSMeshWatchWidgets.appex": sys.argv[4],
}

def bundle_id(info_plist: Path) -> str:
    with info_plist.open("rb") as fh:
        data = plistlib.load(fh)
    ident = data.get("CFBundleIdentifier")
    if not ident:
        raise SystemExit(f"check-release-adim52: FAIL: missing CFBundleIdentifier in {info_plist}")
    return str(ident)

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    with zipfile.ZipFile(ipa) as zf:
        zf.extractall(root)
    missing = []
    mismatched = []
    for rel, want in expected.items():
        info = root / rel / "Info.plist"
        if not info.is_file():
            missing.append(rel)
            continue
        got = bundle_id(info)
        if got != want:
            mismatched.append(f"{rel}: expected {want}, got {got}")
    extras = []
    payload = root / "Payload"
    if payload.is_dir():
        for info in payload.rglob("Info.plist"):
            bundle_dir = info.parent
            if bundle_dir.suffix not in {".app", ".appex"}:
                continue
            rel = bundle_dir.relative_to(root).as_posix()
            if rel in expected:
                continue
            extras.append(f"{rel}: {bundle_id(info)}")
    errors = []
    if missing:
        errors.append("missing bundles:\n  " + "\n  ".join(missing))
    if mismatched:
        errors.append("bundle id mismatch:\n  " + "\n  ".join(mismatched))
    if extras:
        errors.append("unexpected bundles:\n  " + "\n  ".join(sorted(extras)))
    if errors:
        raise SystemExit("check-release-adim52: FAIL: IPA bundle check\n" + "\n".join(errors))
    print("check-release-adim52: IPA bundle IDs OK")
    for rel, want in expected.items():
        print(f"  {rel}: {want}")
PY
}

if [[ "${1:-}" == "--verify-ipa" ]]; then
  [[ $# -eq 3 ]] || fail "usage: check-release-adim52.sh --verify-ipa <ipa> <flavor>"
  verify_ipa_bundle_ids "$2" "$3"
  exit 0
fi


# archive-export.sh must fail closed (no error swallowing).
head -n 12 scripts/archive-export.sh | grep -q 'set -euo pipefail' \
  || fail "archive-export.sh must use set -euo pipefail"

# A command-line -xcconfig would apply PRODUCT_BUNDLE_IDENTIFIER to every target.
if grep -E '^[[:space:]]*-xcconfig([[:space:]]|$)' scripts/archive-export.sh >/dev/null; then
  fail "archive-export.sh must not pass -xcconfig to xcodebuild"
fi
grep -q 'CODE_SIGN_STYLE = Automatic' Config/SharedRelease.xcconfig \
  || fail "SharedRelease.xcconfig must set CODE_SIGN_STYLE = Automatic"

grep -q '__SOSMESH_BUNDLE_ID_IOS__' scripts/ExportOptions.template.plist \
  || fail "ExportOptions.template.plist missing __SOSMESH_BUNDLE_ID_IOS__ placeholder"
grep -q '__SOSMESH_BUNDLE_ID_WATCH__' scripts/ExportOptions.template.plist \
  || fail "ExportOptions.template.plist missing watch bundle placeholder"
grep -q '__SOSMESH_BUNDLE_ID_WIDGETS__' scripts/ExportOptions.template.plist \
  || fail "ExportOptions.template.plist missing widgets bundle placeholder"
grep -q '__SOSMESH_BUNDLE_ID_IOS_WIDGET__' scripts/ExportOptions.template.plist \
  || fail "ExportOptions.template.plist missing iOS widget bundle placeholder"

for flavor in demo staging prod; do
  case "$flavor" in
    demo) xcconfig="Config/Release-Demo.xcconfig" ;;
    staging) xcconfig="Config/Release-Staging.xcconfig" ;;
    prod) xcconfig="Config/Release-Prod.xcconfig" ;;
  esac
  [[ -f "$xcconfig" ]] || fail "missing $xcconfig"
  ios_id="$(grep -E '^[[:space:]]*PRODUCT_BUNDLE_IDENTIFIER[[:space:]]*=' "$xcconfig" | tail -n 1 | sed 's/.*=[[:space:]]*//')"
  ios_id_var="$(grep -E '^[[:space:]]*SOSMESH_BUNDLE_ID_IOS[[:space:]]*=' "$xcconfig" | tail -n 1 | sed 's/.*=[[:space:]]*//')"
  watch_id="$(grep -E '^[[:space:]]*SOSMESH_BUNDLE_ID_WATCH[[:space:]]*=' "$xcconfig" | tail -n 1 | sed 's/.*=[[:space:]]*//')"
  widgets_id="$(grep -E '^[[:space:]]*SOSMESH_BUNDLE_ID_WIDGETS[[:space:]]*=' "$xcconfig" | tail -n 1 | sed 's/.*=[[:space:]]*//')"
  ios_widget_id="$(grep -E '^[[:space:]]*SOSMESH_BUNDLE_ID_IOS_WIDGET[[:space:]]*=' "$xcconfig" | tail -n 1 | sed 's/.*=[[:space:]]*//')"
  [[ -n "$ios_id" && -n "$ios_id_var" && -n "$watch_id" && -n "$widgets_id" && -n "$ios_widget_id" ]] \
    || fail "$xcconfig must define iOS/watch/watch-widgets/iOS-widget bundle IDs"
  [[ "$ios_id" == "$ios_id_var" ]] || fail "$xcconfig SOSMESH_BUNDLE_ID_IOS must match PRODUCT_BUNDLE_IDENTIFIER"
  if [[ "$flavor" == "prod" ]]; then
    [[ "$ios_id" == "com.suleymantarsuslu.sosmesh" ]] || fail "prod iOS bundle id mismatch"
    [[ "$watch_id" == "com.suleymantarsuslu.sosmesh.watchkitapp" ]] || fail "prod watch bundle id mismatch"
    [[ "$widgets_id" == "com.suleymantarsuslu.sosmesh.watchkitapp.widgets" ]] || fail "prod watch widgets bundle id mismatch"
    [[ "$ios_widget_id" == "com.suleymantarsuslu.sosmesh.SOSWidget" ]] || fail "prod iOS widget bundle id mismatch"
  else
    [[ "$ios_id" == "com.suleymantarsuslu.sosmesh.$flavor" ]] || fail "$xcconfig PRODUCT_BUNDLE_IDENTIFIER should be family + .$flavor"
  fi
done

python3 - <<'PY' "$ROOT/SOSMesh/Info.plist" || exit 1
import plistlib
import sys
from pathlib import Path

info_path = Path(sys.argv[1])
with info_path.open("rb") as f:
    info = plistlib.load(f)
modes = info.get("UIBackgroundModes") or []
allowed = {"bluetooth-central", "bluetooth-peripheral"}
extra = set(modes) - allowed
if extra:
    raise SystemExit(f"UIBackgroundModes must only be BLE modes; found extra: {sorted(extra)}")
if not modes:
    raise SystemExit("UIBackgroundModes must include bluetooth-central and bluetooth-peripheral")
PY

for manifest in \
  SOSMesh/PrivacyInfo.xcprivacy \
  ../watchos/SOSMeshWatch/PrivacyInfo.xcprivacy \
  ../watchos/SOSMeshWatchWidgets/PrivacyInfo.xcprivacy; do
  path="$ROOT/$manifest"
  [[ -f "$path" ]] || fail "missing privacy manifest $manifest"
  grep -q '<key>NSPrivacyTracking</key>' "$path" || fail "$manifest missing NSPrivacyTracking"
  grep -A1 'NSPrivacyTracking' "$path" | grep -q '<false/>' \
    || fail "$manifest must set NSPrivacyTracking false"
done

for strings_file in SOSMesh/en.lproj/InfoPlist.strings SOSMesh/tr.lproj/InfoPlist.strings; do
  [[ -f "$ROOT/$strings_file" ]] || fail "missing $strings_file"
  grep -q 'NSBluetoothAlwaysUsageDescription' "$ROOT/$strings_file" \
    || fail "$strings_file must localize Bluetooth usage"
  grep -q 'NSLocationWhenInUseUsageDescription' "$ROOT/$strings_file" \
    || fail "$strings_file must localize location usage (optional flow)"
done

bash scripts/check-xcodeproj-golden.sh

# Localized strings must reference .lproj paths in generated golden (Info.plist localization).
grep -q 'SOSMesh/tr.lproj/InfoPlist.strings' scripts/golden-project.pbxproj \
  || fail "golden pbxproj must reference tr.lproj InfoPlist.strings with SOURCE_ROOT path"
grep -q 'SOSMesh/en.lproj/InfoPlist.strings' scripts/golden-project.pbxproj \
  || fail "golden pbxproj must reference en.lproj InfoPlist.strings with SOURCE_ROOT path"

# Simulated export plist substitution (Linux-safe; no macOS archive).
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
export SOSMESH_RELEASE_FLAVOR=demo
export SOSMESH_APPLE_TEAM_ID=TEAMID0123
export SOSMESH_IOS_PROFILE_NAME="Demo iOS"
export SOSMESH_WATCH_PROFILE_NAME="Demo Watch"
export SOSMESH_WIDGET_PROFILE_NAME="Demo Widgets"
export SOSMESH_IOS_WIDGET_PROFILE_NAME="Demo iOS Widget"
XCCONFIG="Config/Release-Demo.xcconfig"
BUNDLE_ID_IOS="$(grep -E '^[[:space:]]*PRODUCT_BUNDLE_IDENTIFIER[[:space:]]*=' "$XCCONFIG" | tail -n 1 | sed 's/.*=[[:space:]]*//')"
BUNDLE_ID_WATCH="$(grep -E '^[[:space:]]*SOSMESH_BUNDLE_ID_WATCH[[:space:]]*=' "$XCCONFIG" | tail -n 1 | sed 's/.*=[[:space:]]*//')"
BUNDLE_ID_WIDGETS="$(grep -E '^[[:space:]]*SOSMESH_BUNDLE_ID_WIDGETS[[:space:]]*=' "$XCCONFIG" | tail -n 1 | sed 's/.*=[[:space:]]*//')"
BUNDLE_ID_IOS_WIDGET="$(grep -E '^[[:space:]]*SOSMESH_BUNDLE_ID_IOS_WIDGET[[:space:]]*=' "$XCCONFIG" | tail -n 1 | sed 's/.*=[[:space:]]*//')"
sed -e "s/__SOSMESH_APPLE_TEAM_ID__/TEAMID0123/g" \
  -e "s/__SOSMESH_BUNDLE_ID_IOS__/${BUNDLE_ID_IOS}/g" \
  -e "s/__SOSMESH_BUNDLE_ID_WATCH__/${BUNDLE_ID_WATCH}/g" \
  -e "s/__SOSMESH_BUNDLE_ID_WIDGETS__/${BUNDLE_ID_WIDGETS}/g" \
  -e "s/__SOSMESH_BUNDLE_ID_IOS_WIDGET__/${BUNDLE_ID_IOS_WIDGET}/g" \
  -e "s/__SOSMESH_IOS_PROFILE_NAME__/Demo iOS/g" \
  -e "s/__SOSMESH_WATCH_PROFILE_NAME__/Demo Watch/g" \
  -e "s/__SOSMESH_WIDGET_PROFILE_NAME__/Demo Widgets/g" \
  -e "s/__SOSMESH_IOS_WIDGET_PROFILE_NAME__/Demo iOS Widget/g" \
  scripts/ExportOptions.template.plist > "$TMP/ExportOptions-demo.plist"
grep -q "<key>${BUNDLE_ID_IOS}</key>" "$TMP/ExportOptions-demo.plist" \
  || fail "export substitution must embed demo iOS bundle id as provisioning key"
grep -q 'com.suleymantarsuslu.sosmesh.demo.watchkitapp.widgets' "$TMP/ExportOptions-demo.plist" \
  || fail "export substitution must embed demo watch widgets bundle id"
grep -q 'com.suleymantarsuslu.sosmesh.demo.SOSWidget' "$TMP/ExportOptions-demo.plist" \
  || fail "export substitution must embed demo iOS widget bundle id"

# Linux-safe IPA bundle-id check against a synthetic Payload (no real archive).
SYN_IPA="$TMP/synthetic.ipa"
python3 - "$SYN_IPA" <<'PY'
import plistlib
import zipfile
from pathlib import Path
import sys

ipa = Path(sys.argv[1])
payload = {
    "Payload/SOSMesh.app": "com.suleymantarsuslu.sosmesh.demo",
    "Payload/SOSMesh.app/PlugIns/SOSWidget.appex": "com.suleymantarsuslu.sosmesh.demo.SOSWidget",
    "Payload/SOSMesh.app/Watch/SOSMeshWatch.app": "com.suleymantarsuslu.sosmesh.demo.watchkitapp",
    "Payload/SOSMesh.app/Watch/SOSMeshWatch.app/PlugIns/SOSMeshWatchWidgets.appex": "com.suleymantarsuslu.sosmesh.demo.watchkitapp.widgets",
}
root = ipa.parent / "payload-root"
for rel, ident in payload.items():
    info = root / rel / "Info.plist"
    info.parent.mkdir(parents=True, exist_ok=True)
    with info.open("wb") as fh:
        plistlib.dump({"CFBundleIdentifier": ident, "CFBundleName": info.parent.stem}, fh)
with zipfile.ZipFile(ipa, "w") as zf:
    for path in root.rglob("Info.plist"):
        zf.write(path, path.relative_to(root).as_posix())
PY
verify_ipa_bundle_ids "$SYN_IPA" demo

# Negative: a plugin that reuses the app bundle id must fail.
python3 - "$SYN_IPA" "$TMP/synthetic-bad.ipa" <<'PY'
import plistlib
import tempfile
import zipfile
from pathlib import Path
import sys

src, dst = Path(sys.argv[1]), Path(sys.argv[2])
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    with zipfile.ZipFile(src) as zf:
        zf.extractall(root)
    info = root / "Payload/SOSMesh.app/PlugIns/SOSWidget.appex/Info.plist"
    with info.open("rb") as fh:
        data = plistlib.load(fh)
    data["CFBundleIdentifier"] = "com.suleymantarsuslu.sosmesh.demo"
    with info.open("wb") as fh:
        plistlib.dump(data, fh)
    with zipfile.ZipFile(dst, "w") as zf:
        for path in root.rglob("Info.plist"):
            zf.write(path, path.relative_to(root).as_posix())
PY
if verify_ipa_bundle_ids "$TMP/synthetic-bad.ipa" demo >/dev/null 2>"$TMP/bad-ipa.err"; then
  fail "IPA bundle check should fail when a plugin reuses the app bundle id"
fi
grep -q 'bundle id mismatch' "$TMP/bad-ipa.err" \
  || fail "expected a bundle id mismatch from the synthetic negative IPA"

echo "check-release-adim52: OK"
exit 0
