#!/usr/bin/env bash
# ADIM 52 — Archive + IPA export for TestFlight eligibility (macOS + Xcode only).
# No signing secrets in repo: set env vars documented in docs/release/ios.md
# Do not pass -xcconfig to xcodebuild: a command-line xcconfig would override
# every target's PRODUCT_BUNDLE_IDENTIFIER. Flavor xcconfigs are bound to the
# project Release configuration by generate-xcodeproj.py.
set -euo pipefail

if [[ "$(uname -s)" != "Darwin" ]]; then
  echo "ERROR: xcodebuild archive requires macOS with Xcode. This Linux/CI agent cannot produce signed IPAs." >&2
  exit 1
fi

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

FLAVOR="${SOSMESH_RELEASE_FLAVOR:-prod}"
case "$FLAVOR" in
  demo) XCCONFIG="Config/Release-Demo.xcconfig" ;;
  staging) XCCONFIG="Config/Release-Staging.xcconfig" ;;
  prod) XCCONFIG="Config/Release-Prod.xcconfig" ;;
  *)
    echo "Unknown SOSMESH_RELEASE_FLAVOR=$FLAVOR (demo|staging|prod)" >&2
    exit 1
    ;;
esac

read_xcconfig_var() {
  local key=$1
  local file=$2
  local line
  line="$(awk -v k="$key" '$0 ~ "^[[:space:]]*" k "[[:space:]]*=" { l = $0 } END { print l }' "$file")"
  if [[ -z "$line" ]]; then
    echo "ERROR: missing ${key} in ${file}" >&2
    exit 1
  fi
  echo "${line#*=}" | sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//'
}

BUNDLE_ID_IOS="$(read_xcconfig_var PRODUCT_BUNDLE_IDENTIFIER "$XCCONFIG")"
BUNDLE_ID_WATCH="$(read_xcconfig_var SOSMESH_BUNDLE_ID_WATCH "$XCCONFIG")"
BUNDLE_ID_WIDGETS="$(read_xcconfig_var SOSMESH_BUNDLE_ID_WIDGETS "$XCCONFIG")"
BUNDLE_ID_IOS_WIDGET="$(read_xcconfig_var SOSMESH_BUNDLE_ID_IOS_WIDGET "$XCCONFIG")"

: "${SOSMESH_APPLE_TEAM_ID:?Set SOSMESH_APPLE_TEAM_ID (10-char Team ID, not committed)}"
: "${SOSMESH_CODE_SIGN_IDENTITY:=Apple Distribution}"

ASC_PATH="${SOSMESH_ASC_AUTH_KEY_PATH:-}"
ASC_ID="${SOSMESH_ASC_AUTH_KEY_ID:-}"
ASC_ISSUER="${SOSMESH_ASC_AUTH_KEY_ISSUER_ID:-}"
AUTH_ARGS=()
if [[ -n "$ASC_PATH" || -n "$ASC_ID" || -n "$ASC_ISSUER" ]]; then
  if [[ -z "$ASC_PATH" || -z "$ASC_ID" || -z "$ASC_ISSUER" ]]; then
    echo "ERROR: SOSMESH_ASC_AUTH_KEY_PATH, SOSMESH_ASC_AUTH_KEY_ID, and SOSMESH_ASC_AUTH_KEY_ISSUER_ID must all be set together." >&2
    exit 1
  fi
  AUTH_ARGS=(
    -allowProvisioningUpdates
    -authenticationKeyPath "$ASC_PATH"
    -authenticationKeyID "$ASC_ID"
    -authenticationKeyIssuerID "$ASC_ISSUER"
  )
fi

if [[ ${#AUTH_ARGS[@]} -eq 0 ]]; then
  : "${SOSMESH_IOS_PROFILE_NAME:?Set SOSMESH_IOS_PROFILE_NAME (provisioning profile name for iOS app)}"
  : "${SOSMESH_WATCH_PROFILE_NAME:?Set SOSMESH_WATCH_PROFILE_NAME}"
  : "${SOSMESH_WIDGET_PROFILE_NAME:?Set SOSMESH_WIDGET_PROFILE_NAME}"
  : "${SOSMESH_IOS_WIDGET_PROFILE_NAME:?Set SOSMESH_IOS_WIDGET_PROFILE_NAME (provisioning profile name for iOS widget)}"
fi

ARCHIVE_PATH="${SOSMESH_ARCHIVE_PATH:-$ROOT/build/SOSMesh-${FLAVOR}.xcarchive}"
EXPORT_PATH="${SOSMESH_EXPORT_PATH:-$ROOT/build/export-${FLAVOR}}"
EXPORT_OPTS="$ROOT/build/ExportOptions-${FLAVOR}.plist"
mkdir -p "$(dirname "$ARCHIVE_PATH")" "$EXPORT_PATH" "$(dirname "$EXPORT_OPTS")"

# Always generate and confirm the default (prod) project matches golden first.
python3 scripts/generate-xcodeproj.py
cmp -s SOSMesh.xcodeproj/project.pbxproj scripts/golden-project.pbxproj

if [[ "$FLAVOR" != "prod" ]]; then
  python3 scripts/generate-xcodeproj.py --release-xcconfig "$XCCONFIG"
fi

if [[ ${#AUTH_ARGS[@]} -gt 0 ]]; then
  # Automatic signing via ASC API key: do not emit profile names or key material.
  python3 - "$EXPORT_OPTS" "$SOSMESH_APPLE_TEAM_ID" <<'PY'
import pathlib
import sys

out, team = pathlib.Path(sys.argv[1]), sys.argv[2]
out.write_text(
    """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>method</key>
	<string>app-store-connect</string>
	<key>teamID</key>
	<string>"""
    + team
    + """</string>
	<key>uploadSymbols</key>
	<true/>
	<key>signingStyle</key>
	<string>automatic</string>
	<key>signingCertificate</key>
	<string>Apple Distribution</string>
	<key>destination</key>
	<string>export</string>
</dict>
</plist>
"""
)
PY
else
  sed -e "s/__SOSMESH_APPLE_TEAM_ID__/${SOSMESH_APPLE_TEAM_ID}/g" \
    -e "s/__SOSMESH_BUNDLE_ID_IOS__/${BUNDLE_ID_IOS}/g" \
    -e "s/__SOSMESH_BUNDLE_ID_WATCH__/${BUNDLE_ID_WATCH}/g" \
    -e "s/__SOSMESH_BUNDLE_ID_WIDGETS__/${BUNDLE_ID_WIDGETS}/g" \
    -e "s/__SOSMESH_BUNDLE_ID_IOS_WIDGET__/${BUNDLE_ID_IOS_WIDGET}/g" \
    -e "s/__SOSMESH_IOS_PROFILE_NAME__/${SOSMESH_IOS_PROFILE_NAME}/g" \
    -e "s/__SOSMESH_WATCH_PROFILE_NAME__/${SOSMESH_WATCH_PROFILE_NAME}/g" \
    -e "s/__SOSMESH_WIDGET_PROFILE_NAME__/${SOSMESH_WIDGET_PROFILE_NAME}/g" \
    -e "s/__SOSMESH_IOS_WIDGET_PROFILE_NAME__/${SOSMESH_IOS_WIDGET_PROFILE_NAME}/g" \
    scripts/ExportOptions.template.plist > "$EXPORT_OPTS"
fi

echo "Archiving SOSMesh-iOS (flavor=$FLAVOR)…"
xcodebuild archive \
  -project SOSMesh.xcodeproj \
  -scheme SOSMesh-iOS \
  -configuration Release \
  -archivePath "$ARCHIVE_PATH" \
  CODE_SIGNING_ALLOWED=YES \
  CODE_SIGNING_REQUIRED=YES \
  DEVELOPMENT_TEAM="$SOSMESH_APPLE_TEAM_ID" \
  CODE_SIGN_IDENTITY="$SOSMESH_CODE_SIGN_IDENTITY" \
  ${AUTH_ARGS[@]+"${AUTH_ARGS[@]}"}

echo "Exporting IPA…"
xcodebuild -exportArchive \
  -archivePath "$ARCHIVE_PATH" \
  -exportPath "$EXPORT_PATH" \
  -exportOptionsPlist "$EXPORT_OPTS" \
  ${AUTH_ARGS[@]+"${AUTH_ARGS[@]}"}

IPA=""
for candidate in "$EXPORT_PATH"/SOSMesh.ipa "$EXPORT_PATH"/*.ipa; do
  if [[ -f "$candidate" ]]; then
    IPA="$candidate"
    break
  fi
done
if [[ -z "$IPA" ]]; then
  echo "ERROR: no IPA found under $EXPORT_PATH" >&2
  exit 1
fi
bash scripts/check-release-adim52.sh --verify-ipa "$IPA" "$FLAVOR"

echo "Done. Archive: $ARCHIVE_PATH"
echo "Export dir: $EXPORT_PATH"
echo "TestFlight upload: BLOCKED_APPROVAL — run Transporter or xcrun altool only after user approval (docs/release/ios.md)."
