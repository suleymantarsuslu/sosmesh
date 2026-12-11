#!/usr/bin/env python3
"""Generate a minimal SOSMesh.xcodeproj for CI xcodebuild (ADIM 31, release ADIM 52)."""
from __future__ import annotations

import argparse
from pathlib import Path
import textwrap

ROOT = Path(__file__).resolve().parents[1]
PROJ = ROOT / "SOSMesh.xcodeproj" / "project.pbxproj"
PROJ.parent.mkdir(parents=True, exist_ok=True)

FLAVOR_XCCONFIGS = {
    "Config/Release-Demo.xcconfig": "Release-Demo.xcconfig",
    "Config/Release-Staging.xcconfig": "Release-Staging.xcconfig",
    "Config/Release-Prod.xcconfig": "Release-Prod.xcconfig",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--release-xcconfig",
        default="Config/Release-Prod.xcconfig",
        help="Flavor xcconfig bound as the project Release baseConfigurationReference",
    )
    return parser.parse_args()


ARGS = parse_args()
RELEASE_XCCONFIG = ARGS.release_xcconfig
if RELEASE_XCCONFIG not in FLAVOR_XCCONFIGS:
    raise SystemExit(
        f"FAIL: --release-xcconfig must be one of {sorted(FLAVOR_XCCONFIGS)}, got {RELEASE_XCCONFIG}"
    )
if not (ROOT / RELEASE_XCCONFIG).is_file():
    raise SystemExit(f"FAIL: release xcconfig not found: {ROOT / RELEASE_XCCONFIG}")

APP_SOURCES = [
    "SOSMesh/SOSMeshApp.swift",
    "SOSMesh/AppModel.swift",
    "SOSMesh/RootTabView.swift",
    "SOSMesh/Features/HomeView.swift",
    "SOSMesh/Features/AudioPlayer.swift",
    "SOSMesh/Features/CameraPickerView.swift",
    "SOSMesh/Features/VoiceRecorder.swift",
    "SOSMesh/Features/SosNotificationManager.swift",
    "SOSMesh/Features/SosSentConfirmationView.swift",
    "SOSMesh/Features/SosDeliveredModal.swift",
    "SOSMesh/Features/SosFollowUpView.swift",
    "SOSMesh/Features/DeliveredModalTracker.swift",
    "SOSMesh/Features/OpenCaseTracker.swift",
    "SOSMesh/Features/RelayDeliveryCounter.swift",
    "SOSMesh/Features/CrossPlatformFaultViews.swift",
    "SOSMesh/Features/StatusView.swift",
    "SOSMesh/Features/RelayView.swift",
    "SOSMesh/Features/SettingsView.swift",
    "SOSMesh/Features/PermissionGateView.swift",
    "SOSMesh/Features/EmergencyCall112Link.swift",
    "SOSMesh/Features/EmergencyCall112Button.swift",
    "SOSMesh/Features/EmergencyNumberProvider.swift",
    "SOSMesh/Features/NotificationHistoryStore.swift",
    "SOSMesh/Features/NotificationsView.swift",
    "SOSMesh/DesignSystem/DesignSystem.swift",
    "SOSMesh/DesignSystem/SOSCard.swift",
    "SOSMesh/DesignSystem/SOSButton.swift",
    "SOSMesh/Permissions/LiveAppPermissionProbe.swift",
    "SOSMesh/Crypto/SosCryptoConfiguration.swift",
    "SOSMesh/Storage/OutboxStorePaths.swift",
    "SOSMesh/Companion/PhoneWatchSessionManager.swift",
    "SOSMesh/Companion/PhoneWatchOutboxAdapter.swift",
    "SOSMesh/Companion/PhoneWatchCompanionHolder.swift",
    "CoreBLE/BleCentralCoordinator.swift",
    "CoreBLE/BlePeripheralCoordinator.swift",
    "CoreBLE/BleBackgroundConfiguration.swift",
    "CoreBLE/BleGattBridge.swift",
    "CoreBLE/LiveBleMeshRadio.swift",
]

WATCH_APP_SOURCES = [
    "../watchos/SOSMeshWatch/SOSMeshWatchApp.swift",
    "../watchos/SOSMeshWatch/WatchAppModel.swift",
    "../watchos/SOSMeshWatch/WatchRootView.swift",
    "../watchos/SOSMeshWatch/WatchSessionBridge.swift",
    "../watchos/SOSMeshWatch/EmergencyNumberProvider.swift",
]

WATCH_WIDGET_SOURCES = [
    "../watchos/SOSMeshWatchWidgets/SOSMeshWatchWidgetsBundle.swift",
    "../watchos/SOSMeshWatch/Complications/SOSMeshComplicationWidget.swift",
]

IOS_WIDGET_SOURCES = [
    "SOSWidget/SOSWidget.swift",
    "SOSWidget/SOSWidgetBundle.swift",
]

# Info.plist is a file reference only (INFOPLIST_FILE); not copied in Resources.
IOS_WIDGET_RESOURCES = [
    "SOSWidget/Info.plist",
    "SOSWidget/en.lproj/Localizable.strings",
    "SOSWidget/tr.lproj/Localizable.strings",
]

WATCH_RESOURCES = [
    "../watchos/SOSMeshWatch/Info.plist",
    "../watchos/SOSMeshWatch/PrivacyInfo.xcprivacy",
    "../watchos/SOSMeshWatch/Assets.xcassets",
    "../watchos/SOSMeshWatch/en.lproj/Localizable.strings",
    "../watchos/SOSMeshWatch/tr.lproj/Localizable.strings",
]

WATCH_WIDGET_RESOURCES = [
    "../watchos/SOSMeshWatchWidgets/PrivacyInfo.xcprivacy",
]
# Complication strings live in the Watch app tree; reuse those file refs in the
# widget Resources phase (do not duplicate PBXFileReference entries).
WATCH_WIDGET_LOCALIZED_RESOURCES = [
    "../watchos/SOSMeshWatch/en.lproj/Localizable.strings",
    "../watchos/SOSMeshWatch/tr.lproj/Localizable.strings",
]

RESOURCES = [
    "SOSMesh/Info.plist",
    "SOSMesh/SOSMesh.entitlements",
    "SOSMesh/PrivacyInfo.xcprivacy",
    "SOSMesh/tr.lproj/Localizable.strings",
    "SOSMesh/en.lproj/Localizable.strings",
    "SOSMesh/tr.lproj/InfoPlist.strings",
    "SOSMesh/en.lproj/InfoPlist.strings",
    "SOSMesh/Assets.xcassets",
]

IOS_COPY_RESOURCES = [
    "SOSMesh/PrivacyInfo.xcprivacy",
    "SOSMesh/tr.lproj/Localizable.strings",
    "SOSMesh/en.lproj/Localizable.strings",
    "SOSMesh/tr.lproj/InfoPlist.strings",
    "SOSMesh/en.lproj/InfoPlist.strings",
    "SOSMesh/Assets.xcassets",
]

IOS_COPY_FIXTURES = [
    "../../packages/fixtures/transport/state-transitions.json",
]

TEST_SOURCES = [
    "SOSMeshTests/SOSMeshCoreLinkTests.swift",
    "SOSMeshTests/LocalizationCompletenessTests.swift",
    "SOSMeshTests/AppModelPermissionGateTests.swift",
    "SOSMeshTests/EmergencyCall112LinkTests.swift",
    "SOSMeshTests/SosCryptoConfigurationErrorTests.swift",
    "SOSMeshTests/OpenCaseTrackerTests.swift",
    "SOSMeshTests/RelayDeliveryCounterTests.swift",
    "SOSMeshTests/DeliveredModalTrackerTests.swift",
    "SOSMeshCore/Tests/SOSMeshCoreTests/AttachmentUploadCoordinatorTests.swift",
]


# Source-tree completeness: every .swift under these roots must be in a generator
# list (and therefore in an Xcode target). Paths are relative to apps/ios.
SOURCE_SWIFT_TREES = [
    "SOSMesh",
    "CoreBLE",
    "SOSWidget",
    "../watchos/SOSMeshWatch",
    "../watchos/SOSMeshWatchWidgets",
]

# Folders that are intentionally not globbed into the Xcode generator lists.
# SOSMeshCore is built via Package.swift (library + SOSMeshCoreTests).
# SOSMeshTests membership is the curated TEST_SOURCES list, not a folder glob.
EXCLUDED_SWIFT_TREES = {
    "SOSMeshCore": (
        "Swift package: SOSMeshCore and SOSMeshCoreTests targets live in "
        "SOSMeshCore/Package.swift, not in this Xcode generator."
    ),
    "SOSMeshTests": (
        "Xcode unit-test target membership is the curated TEST_SOURCES list, "
        "not a folder glob."
    ),
}


def listed_swift_paths() -> set[str]:
    return set(
        APP_SOURCES
        + TEST_SOURCES
        + WATCH_APP_SOURCES
        + WATCH_WIDGET_SOURCES
        + IOS_WIDGET_SOURCES
    )


def assert_source_lists_complete() -> None:
    """FAIL if a source-tree .swift file is missing from the generator lists."""
    import os
    import sys

    listed = listed_swift_paths()
    errors: list[str] = []
    for rel in sorted(listed):
        if not (ROOT / rel).is_file():
            errors.append(f"listed in generator but missing on disk: {rel}")

    for tree in SOURCE_SWIFT_TREES:
        root = ROOT / tree
        if not root.is_dir():
            errors.append(f"source tree does not exist: {tree}")
            continue
        for path in sorted(root.rglob("*.swift")):
            rel = Path(os.path.relpath(path, ROOT)).as_posix()
            if rel not in listed:
                errors.append(f"on disk but not in any target source list: {rel}")

    if errors:
        print("FAIL: generate-xcodeproj source list is incomplete:", file=sys.stderr)
        for item in errors:
            print(f"  {item}", file=sys.stderr)
        print("\nExplicitly excluded trees:", file=sys.stderr)
        for name, reason in EXCLUDED_SWIFT_TREES.items():
            print(f"  {name}: {reason}", file=sys.stderr)
        raise SystemExit(1)


def uid(n: int) -> str:
    return f"A31{n:04d}0000000000000001"


def uid37(n: int) -> str:
    return f"A37{n:04d}0000000000000001"


def uid38(n: int) -> str:
    return f"A38{n:04d}0000000000000001"


assert_source_lists_complete()

lines = []
lines.append("// !$*UTF8*$!")
lines.append("{")
lines.append("\tarchiveVersion = 1;")
lines.append("\tclasses = {")
lines.append("\t};")
lines.append("\tobjectVersion = 56;")
lines.append("\tobjects = {")

# File references
all_source_paths = APP_SOURCES + TEST_SOURCES + WATCH_APP_SOURCES + WATCH_WIDGET_SOURCES + IOS_WIDGET_SOURCES
file_refs = {}
for i, path in enumerate(
    all_source_paths
    + RESOURCES
    + WATCH_RESOURCES
    + WATCH_WIDGET_RESOURCES
    + IOS_WIDGET_RESOURCES
    + IOS_COPY_FIXTURES,
    start=1,
):
    ref = uid(i)
    file_refs[path] = ref
    isa = "PBXFileReference"
    last = path.split("/")[-1]
    use_source_root = path.startswith("../") or path.startswith("SOSMeshCore/")
    if path.endswith(".swift"):
        if use_source_root:
            lines.append(
                f"\t\t{ref} /* {last} */ = {{isa = {isa}; lastKnownFileType = sourcecode.swift; path = {path}; sourceTree = SOURCE_ROOT; }};"
            )
        else:
            lines.append(
                f"\t\t{ref} /* {last} */ = {{isa = {isa}; lastKnownFileType = sourcecode.swift; path = {last}; sourceTree = \"<group>\"; }};"
            )
    elif path.endswith(".plist"):
        if path.startswith("../"):
            lines.append(
                f"\t\t{ref} /* {last} */ = {{isa = {isa}; lastKnownFileType = text.plist.xml; path = {path}; sourceTree = SOURCE_ROOT; }};"
            )
        else:
            lines.append(
                f"\t\t{ref} /* {last} */ = {{isa = {isa}; lastKnownFileType = text.plist.xml; path = {last}; sourceTree = \"<group>\"; }};"
            )
    elif path.endswith(".strings"):
        if ".lproj/" in path:
            lines.append(
                f"\t\t{ref} /* {last} */ = {{isa = {isa}; lastKnownFileType = text.plist.strings; path = {path}; sourceTree = SOURCE_ROOT; }};"
            )
        else:
            lines.append(
                f"\t\t{ref} /* {last} */ = {{isa = {isa}; lastKnownFileType = text.plist.strings; path = {last}; sourceTree = \"<group>\"; }};"
            )
    elif path.endswith(".xcassets"):
        lines.append(f"\t\t{ref} /* {last} */ = {{isa = {isa}; lastKnownFileType = folder.assetcatalog; path = {last}; sourceTree = \"<group>\"; }};")
    elif path.endswith(".xcprivacy"):
        if path.startswith("../"):
            lines.append(
                f"\t\t{ref} /* {last} */ = {{isa = {isa}; lastKnownFileType = text.xml; path = {path}; sourceTree = SOURCE_ROOT; }};"
            )
        else:
            lines.append(
                f"\t\t{ref} /* {last} */ = {{isa = {isa}; lastKnownFileType = text.xml; path = {last}; sourceTree = \"<group>\"; }};"
            )
    elif path.endswith(".entitlements"):
        lines.append(
            f"\t\t{ref} /* {last} */ = {{isa = {isa}; lastKnownFileType = text.plist.entitlements; path = {last}; sourceTree = \"<group>\"; }};"
        )
    elif path.endswith(".json"):
        if path.startswith("../"):
            lines.append(
                f"\t\t{ref} /* {last} */ = {{isa = {isa}; lastKnownFileType = text.json; name = {last}; path = {path}; sourceTree = SOURCE_ROOT; }};"
            )
        else:
            lines.append(
                f"\t\t{ref} /* {last} */ = {{isa = {isa}; lastKnownFileType = text.json; path = {last}; sourceTree = \"<group>\"; }};"
            )

prod_ref = uid(9001)
lines.append(f"\t\t{prod_ref} /* SOSMesh.app */ = {{isa = PBXFileReference; explicitFileType = wrapper.application; includeInIndex = 0; path = SOSMesh.app; sourceTree = BUILT_PRODUCTS_DIR; }};")
test_prod_ref = uid(9002)
lines.append(f"\t\t{test_prod_ref} /* SOSMeshTests.xctest */ = {{isa = PBXFileReference; explicitFileType = wrapper.cfbundle; includeInIndex = 0; path = SOSMeshTests.xctest; sourceTree = BUILT_PRODUCTS_DIR; }};")
watch_prod_ref = uid37(9001)
lines.append(f"\t\t{watch_prod_ref} /* SOSMeshWatch.app */ = {{isa = PBXFileReference; explicitFileType = wrapper.application; includeInIndex = 0; path = SOSMeshWatch.app; sourceTree = BUILT_PRODUCTS_DIR; }};")
watch_widget_prod_ref = uid37(9002)
lines.append(
    f"\t\t{watch_widget_prod_ref} /* SOSMeshWatchWidgets.appex */ = {{isa = PBXFileReference; explicitFileType = \"wrapper.app-extension\"; includeInIndex = 0; path = SOSMeshWatchWidgets.appex; sourceTree = BUILT_PRODUCTS_DIR; }};"
)
ios_widget_prod_ref = uid38(9001)
lines.append(
    f"\t\t{ios_widget_prod_ref} /* SOSWidget.appex */ = {{isa = PBXFileReference; explicitFileType = \"wrapper.app-extension\"; includeInIndex = 0; path = SOSWidget.appex; sourceTree = BUILT_PRODUCTS_DIR; }};"
)

# Groups
main_group = uid(8000)
products_group = uid(8001)
app_group = uid(8002)
coreble_group = uid(8003)
features_group = uid(8004)
tests_group = uid(8005)
design_system_group = uid(8006)
permissions_group = uid(8007)
crypto_group = uid(8008)
storage_group = uid(8009)
watch_group = uid37(8001)
watch_widget_group = uid37(8002)
companion_group = uid37(8003)
ios_widget_group = uid38(8001)
config_group = uid(8010)
xcconfig_demo_ref = uid(9801)
xcconfig_staging_ref = uid(9802)
xcconfig_prod_ref = uid(9803)
XCCONFIG_REFS = {
    "Config/Release-Demo.xcconfig": xcconfig_demo_ref,
    "Config/Release-Staging.xcconfig": xcconfig_staging_ref,
    "Config/Release-Prod.xcconfig": xcconfig_prod_ref,
}
release_xcconfig_ref = XCCONFIG_REFS[RELEASE_XCCONFIG]
release_xcconfig_name = FLAVOR_XCCONFIGS[RELEASE_XCCONFIG]

lines.append(
    f"\t\t{products_group} = {{isa = PBXGroup; children = ({prod_ref} /* SOSMesh.app */, {test_prod_ref} /* SOSMeshTests.xctest */, {watch_prod_ref} /* SOSMeshWatch.app */, {watch_widget_prod_ref} /* SOSMeshWatchWidgets.appex */, {ios_widget_prod_ref} /* SOSWidget.appex */); name = Products; sourceTree = \"<group>\"; }};"
)

feat_children = ", ".join(file_refs[p] + f" /* {p.split('/')[-1]} */" for p in APP_SOURCES if "Features/" in p)
lines.append(f"\t\t{features_group} = {{isa = PBXGroup; children = ({feat_children}); path = Features; sourceTree = \"<group>\"; }};")

design_children = ", ".join(file_refs[p] + f" /* {p.split('/')[-1]} */" for p in APP_SOURCES if "DesignSystem/" in p)
lines.append(f"\t\t{design_system_group} = {{isa = PBXGroup; children = ({design_children}); path = DesignSystem; sourceTree = \"<group>\"; }};")

ble_children = ", ".join(file_refs[p] + f" /* {p.split('/')[-1]} */" for p in APP_SOURCES if p.startswith("CoreBLE"))
lines.append(f"\t\t{coreble_group} = {{isa = PBXGroup; children = ({ble_children}); path = CoreBLE; sourceTree = \"<group>\"; }};")

companion_children = ", ".join(
    file_refs[p] + f" /* {p.split('/')[-1]} */" for p in APP_SOURCES if p.startswith("SOSMesh/Companion/")
)
lines.append(f"\t\t{companion_group} = {{isa = PBXGroup; children = ({companion_children}); path = Companion; sourceTree = \"<group>\"; }};")

permissions_children = ", ".join(
    file_refs[p] + f" /* {p.split('/')[-1]} */" for p in APP_SOURCES if p.startswith("SOSMesh/Permissions/")
)
lines.append(
    f"\t\t{permissions_group} = {{isa = PBXGroup; children = ({permissions_children}); path = Permissions; sourceTree = \"<group>\"; }};"
)

crypto_children = ", ".join(
    file_refs[p] + f" /* {p.split('/')[-1]} */" for p in APP_SOURCES if p.startswith("SOSMesh/Crypto/")
)
lines.append(f"\t\t{crypto_group} = {{isa = PBXGroup; children = ({crypto_children}); path = Crypto; sourceTree = \"<group>\"; }};")

storage_children = ", ".join(
    file_refs[p] + f" /* {p.split('/')[-1]} */" for p in APP_SOURCES if p.startswith("SOSMesh/Storage/")
)
lines.append(f"\t\t{storage_group} = {{isa = PBXGroup; children = ({storage_children}); path = Storage; sourceTree = \"<group>\"; }};")

watch_children = ", ".join(file_refs[p] + f" /* {p.split('/')[-1]} */" for p in WATCH_APP_SOURCES)
lines.append(f"\t\t{watch_group} = {{isa = PBXGroup; children = ({watch_children}); name = SOSMeshWatch; path = ../watchos/SOSMeshWatch; sourceTree = \"<group>\"; }};")

watch_widget_children = ", ".join(file_refs[p] + f" /* {p.split('/')[-1]} */" for p in WATCH_WIDGET_SOURCES)
lines.append(
    f"\t\t{watch_widget_group} = {{isa = PBXGroup; children = ({watch_widget_children}); name = SOSMeshWatchWidgets; path = ../watchos/SOSMeshWatchWidgets; sourceTree = \"<group>\"; }};"
)

ios_widget_children = ", ".join(
    file_refs[p] + f" /* {p.split('/')[-1]} */" for p in IOS_WIDGET_SOURCES + IOS_WIDGET_RESOURCES
)
lines.append(
    f"\t\t{ios_widget_group} = {{isa = PBXGroup; children = ({ios_widget_children}); path = SOSWidget; sourceTree = \"<group>\"; }};"
)
lines.append(
    f"\t\t{xcconfig_demo_ref} /* Release-Demo.xcconfig */ = {{isa = PBXFileReference; lastKnownFileType = text.xcconfig; path = \"Release-Demo.xcconfig\"; sourceTree = \"<group>\"; }};"
)
lines.append(
    f"\t\t{xcconfig_staging_ref} /* Release-Staging.xcconfig */ = {{isa = PBXFileReference; lastKnownFileType = text.xcconfig; path = \"Release-Staging.xcconfig\"; sourceTree = \"<group>\"; }};"
)
lines.append(
    f"\t\t{xcconfig_prod_ref} /* Release-Prod.xcconfig */ = {{isa = PBXFileReference; lastKnownFileType = text.xcconfig; path = \"Release-Prod.xcconfig\"; sourceTree = \"<group>\"; }};"
)
lines.append(
    f"\t\t{config_group} /* Config */ = {{isa = PBXGroup; children = ({xcconfig_demo_ref} /* Release-Demo.xcconfig */, {xcconfig_staging_ref} /* Release-Staging.xcconfig */, {xcconfig_prod_ref} /* Release-Prod.xcconfig */); path = Config; sourceTree = \"<group>\"; }};"
)

app_children = []
for p in APP_SOURCES:
    if p.startswith("CoreBLE/"):
        continue
    if "Features/" in p:
        continue
    if "DesignSystem/" in p:
        continue
    if p.startswith("SOSMesh/Companion/"):
        continue
    if p.startswith("SOSMesh/Permissions/"):
        continue
    if p.startswith("SOSMesh/Crypto/"):
        continue
    if p.startswith("SOSMesh/Storage/"):
        continue
    app_children.append(f"{file_refs[p]} /* {p.split('/')[-1]} */")
app_children.append(f"{features_group} /* Features */")
app_children.append(f"{design_system_group} /* DesignSystem */")
app_children.append(f"{companion_group} /* Companion */")
app_children.append(f"{permissions_group} /* Permissions */")
app_children.append(f"{crypto_group} /* Crypto */")
app_children.append(f"{storage_group} /* Storage */")
app_children.append(f"{file_refs['SOSMesh/tr.lproj/Localizable.strings']} /* Localizable.strings */")
app_children.append(f"{file_refs['SOSMesh/en.lproj/Localizable.strings']} /* Localizable.strings */")
app_children.append(f"{file_refs['SOSMesh/Assets.xcassets']} /* Assets.xcassets */")
app_children.append(f"{file_refs['SOSMesh/Info.plist']} /* Info.plist */")
app_children.append(f"{file_refs['SOSMesh/SOSMesh.entitlements']} /* SOSMesh.entitlements */")
app_children.append(f"{file_refs['SOSMesh/PrivacyInfo.xcprivacy']} /* PrivacyInfo.xcprivacy */")
lines.append(f"\t\t{app_group} = {{isa = PBXGroup; children = ({', '.join(app_children)}); path = SOSMesh; sourceTree = \"<group>\"; }};")

test_children = ", ".join(file_refs[p] + f" /* {p.split('/')[-1]} */" for p in TEST_SOURCES)
lines.append(f"\t\t{tests_group} = {{isa = PBXGroup; children = ({test_children}); path = SOSMeshTests; sourceTree = \"<group>\"; }};")

lines.append(
    f"\t\t{main_group} = {{isa = PBXGroup; children = ({app_group} /* SOSMesh */, {coreble_group} /* CoreBLE */, {watch_group} /* SOSMeshWatch */, {watch_widget_group} /* SOSMeshWatchWidgets */, {ios_widget_group} /* SOSWidget */, {config_group} /* Config */, {tests_group} /* SOSMeshTests */, {products_group} /* Products */); sourceTree = \"<group>\"; }};"
)

# Build phases
app_sources_phase = uid(7001)
test_sources_phase = uid(7002)
resources_phase = uid(7003)
frameworks_phase = uid(7004)
test_frameworks_phase = uid(7005)
fixture_copy_phase = uid(7098)
WATCH_EMBED_BUILD_FILE = "A3B90010000000000000001"
WATCH_EMBED_PHASE = "A3B90020000000000000001"
WATCH_DEPENDENCY = "A3B90030000000000000001"
WATCH_DEPENDENCY_PROXY = "A3B90040000000000000001"
IOS_WIDGET_EMBED_BUILD_FILE = "A3B90110000000000000001"
IOS_WIDGET_EMBED_PHASE = "A3B90120000000000000001"
IOS_WIDGET_DEPENDENCY = "A3B90130000000000000001"
IOS_WIDGET_DEPENDENCY_PROXY = "A3B90140000000000000001"
WATCH_WIDGET_EMBED_BUILD_FILE = "A3B90210000000000000001"
WATCH_WIDGET_EMBED_PHASE = "A3B90220000000000000001"
WATCH_WIDGET_DEPENDENCY = "A3B90230000000000000001"
WATCH_WIDGET_DEPENDENCY_PROXY = "A3B90240000000000000001"
ios_widget_sources_phase = uid38(7001)
ios_widget_frameworks_phase = uid38(7002)
ios_widget_resources_phase = uid38(7003)
watch_sources_phase = uid37(7001)
watch_resources_phase = uid37(7002)
watch_frameworks_phase = uid37(7003)
watch_widget_sources_phase = uid37(7004)
watch_widget_frameworks_phase = uid37(7005)
watch_widget_resources_phase = uid37(7006)

app_build_files = []
for p in APP_SOURCES:
    bf = uid(6000 + len(app_build_files))
    lines.append(f"\t\t{bf} /* {p.split('/')[-1]} in Sources */ = {{isa = PBXBuildFile; fileRef = {file_refs[p]} /* {p.split('/')[-1]} */; }};")
    app_build_files.append(bf)

test_build_files = []
for p in TEST_SOURCES:
    bf = uid(6500 + len(test_build_files))
    lines.append(f"\t\t{bf} /* {p.split('/')[-1]} in Sources */ = {{isa = PBXBuildFile; fileRef = {file_refs[p]} /* {p.split('/')[-1]} */; }};")
    test_build_files.append(bf)

watch_build_files = []
for p in WATCH_APP_SOURCES:
    bf = uid37(6000 + len(watch_build_files))
    lines.append(f"\t\t{bf} /* {p.split('/')[-1]} in Sources */ = {{isa = PBXBuildFile; fileRef = {file_refs[p]} /* {p.split('/')[-1]} */; }};")
    watch_build_files.append(bf)

watch_widget_build_files = []
for p in WATCH_WIDGET_SOURCES:
    bf = uid37(6100 + len(watch_widget_build_files))
    lines.append(f"\t\t{bf} /* {p.split('/')[-1]} in Sources */ = {{isa = PBXBuildFile; fileRef = {file_refs[p]} /* {p.split('/')[-1]} */; }};")
    watch_widget_build_files.append(bf)

ios_widget_build_files = []
for p in IOS_WIDGET_SOURCES:
    bf = uid38(6100 + len(ios_widget_build_files))
    lines.append(f"\t\t{bf} /* {p.split('/')[-1]} in Sources */ = {{isa = PBXBuildFile; fileRef = {file_refs[p]} /* {p.split('/')[-1]} */; }};")
    ios_widget_build_files.append(bf)

# Local packages and framework build files (referenced by build phases below)
pkg_core = uid(5001)
pkg_contracts = uid(5002)
lines.append(f"\t\t{pkg_core} /* XCLocalSwiftPackageReference \"SOSMeshCore\" */ = {{isa = XCLocalSwiftPackageReference; relativePath = SOSMeshCore; }};")
lines.append(
    f"\t\t{pkg_contracts} /* XCLocalSwiftPackageReference \"contracts-swift\" */ = {{isa = XCLocalSwiftPackageReference; relativePath = ../../packages/contracts-swift; }};"
)

prod_dep_core = uid(5101)
prod_dep_contracts = uid(5102)
prod_dep_core_watch = uid37(5103)
fw_core_app = uid(6701)
fw_contracts_app = uid(6702)
fw_core_test = uid(6703)
fw_core_watch = uid37(6710)
fw_core_watch_widget = uid37(6711)
wc_ios_bf = uid37(6720)
wc_watch_bf = uid37(6721)
wk_bf = uid37(6722)
ios_widget_wk_bf = uid38(6722)
wc_ios_ref = uid37(6801)
wc_watch_ref = uid37(6802)
wk_ref = uid37(6803)

lines.append(
    f"\t\t{fw_core_app} /* SOSMeshCore in Frameworks */ = {{isa = PBXBuildFile; productRef = {prod_dep_core} /* SOSMeshCore */; }};"
)
lines.append(
    f"\t\t{fw_contracts_app} /* SOSMeshContracts in Frameworks */ = {{isa = PBXBuildFile; productRef = {prod_dep_contracts} /* SOSMeshContracts */; }};"
)
lines.append(
    f"\t\t{fw_core_test} /* SOSMeshCore in Frameworks */ = {{isa = PBXBuildFile; productRef = {prod_dep_core} /* SOSMeshCore */; }};"
)
lines.append(
    f"\t\t{fw_core_watch} /* SOSMeshCore in Frameworks */ = {{isa = PBXBuildFile; productRef = {prod_dep_core_watch} /* SOSMeshCore */; }};"
)
lines.append(
    f"\t\t{fw_core_watch_widget} /* SOSMeshCore in Frameworks */ = {{isa = PBXBuildFile; productRef = {prod_dep_core_watch} /* SOSMeshCore */; }};"
)
lines.append(f"\t\t{wc_ios_bf} /* WatchConnectivity.framework in Frameworks */ = {{isa = PBXBuildFile; fileRef = {wc_ios_ref} /* WatchConnectivity.framework */; }};")
lines.append(f"\t\t{wc_watch_bf} /* WatchConnectivity.framework in Frameworks */ = {{isa = PBXBuildFile; fileRef = {wc_watch_ref} /* WatchConnectivity.framework */; }};")
lines.append(f"\t\t{wk_bf} /* WidgetKit.framework in Frameworks */ = {{isa = PBXBuildFile; fileRef = {wk_ref} /* WidgetKit.framework */; }};")
lines.append(f"\t\t{ios_widget_wk_bf} /* WidgetKit.framework in Frameworks */ = {{isa = PBXBuildFile; fileRef = {wk_ref} /* WidgetKit.framework */; }};")
lines.append(f"\t\t{wc_ios_ref} /* WatchConnectivity.framework */ = {{isa = PBXFileReference; lastKnownFileType = wrapper.framework; name = WatchConnectivity.framework; path = System/Library/Frameworks/WatchConnectivity.framework; sourceTree = SDKROOT; }};")
lines.append(f"\t\t{wc_watch_ref} /* WatchConnectivity.framework */ = {{isa = PBXFileReference; lastKnownFileType = wrapper.framework; name = WatchConnectivity.framework; path = System/Library/Frameworks/WatchConnectivity.framework; sourceTree = SDKROOT; }};")
lines.append(f"\t\t{wk_ref} /* WidgetKit.framework */ = {{isa = PBXFileReference; lastKnownFileType = wrapper.framework; name = WidgetKit.framework; path = System/Library/Frameworks/WidgetKit.framework; sourceTree = SDKROOT; }};")
lines.append(
    f"\t\t{prod_dep_core} /* SOSMeshCore */ = {{isa = XCSwiftPackageProductDependency; productName = SOSMeshCore; package = {pkg_core} /* SOSMeshCore */; }};"
)
lines.append(
    f"\t\t{prod_dep_core_watch} /* SOSMeshCore */ = {{isa = XCSwiftPackageProductDependency; productName = SOSMeshCore; package = {pkg_core} /* SOSMeshCore */; }};"
)
lines.append(
    f"\t\t{prod_dep_contracts} /* SOSMeshContracts */ = {{isa = XCSwiftPackageProductDependency; productName = SOSMeshContracts; package = {pkg_contracts} /* contracts-swift */; }};"
)

res_build_files = []
for idx, p in enumerate(IOS_COPY_RESOURCES):
    bf = uid(6600 + idx)
    label = p.split("/")[-1]
    lines.append(
        f"\t\t{bf} /* {label} in Resources */ = {{isa = PBXBuildFile; fileRef = {file_refs[p]} /* {label} */; }};"
    )
    res_build_files.append(bf)

fixture_copy_build_files = []
for idx, p in enumerate(IOS_COPY_FIXTURES):
    bf = uid(6998 + idx)
    label = p.split("/")[-1]
    lines.append(
        f"\t\t{bf} /* {label} in CopyFiles */ = {{isa = PBXBuildFile; fileRef = {file_refs[p]} /* {label} */; }};"
    )
    fixture_copy_build_files.append(bf)

watch_res_build_files = []
for idx, p in enumerate(WATCH_RESOURCES):
    if p.endswith(".plist") or p.endswith("Info.plist"):
        continue
    bf = uid37(6600 + idx)
    label = p.split("/")[-1]
    lines.append(
        f"\t\t{bf} /* {label} in Resources */ = {{isa = PBXBuildFile; fileRef = {file_refs[p]} /* {label} */; }};"
    )
    watch_res_build_files.append(bf)

watch_widget_res_build_files = []
for idx, p in enumerate(WATCH_WIDGET_RESOURCES + WATCH_WIDGET_LOCALIZED_RESOURCES):
    bf = uid37(6650 + idx)
    label = p.split("/")[-1]
    lines.append(
        f"\t\t{bf} /* {label} in Resources */ = {{isa = PBXBuildFile; fileRef = {file_refs[p]} /* {label} */; }};"
    )
    watch_widget_res_build_files.append(bf)

ios_widget_res_build_files = []
for idx, p in enumerate(IOS_WIDGET_RESOURCES):
    if p.endswith(".plist") or p.endswith("Info.plist"):
        continue
    bf = uid38(6650 + idx)
    label = p.split("/")[-1]
    lines.append(
        f"\t\t{bf} /* {label} in Resources */ = {{isa = PBXBuildFile; fileRef = {file_refs[p]} /* {label} */; }};"
    )
    ios_widget_res_build_files.append(bf)

lines.append(
    f"\t\t{app_sources_phase} /* Sources */ = {{isa = PBXSourcesBuildPhase; buildActionMask = 2147483647; files = ({', '.join(f'{b} /* in Sources */' for b in app_build_files)}); runOnlyForDeploymentPostprocessing = 0; }};"
)
lines.append(
    f"\t\t{test_sources_phase} /* Sources */ = {{isa = PBXSourcesBuildPhase; buildActionMask = 2147483647; files = ({', '.join(f'{b} /* in Sources */' for b in test_build_files)}); runOnlyForDeploymentPostprocessing = 0; }};"
)
lines.append(
    f"\t\t{watch_sources_phase} /* Sources */ = {{isa = PBXSourcesBuildPhase; buildActionMask = 2147483647; files = ({', '.join(f'{b} /* in Sources */' for b in watch_build_files)}); runOnlyForDeploymentPostprocessing = 0; }};"
)
lines.append(
    f"\t\t{watch_widget_sources_phase} /* Sources */ = {{isa = PBXSourcesBuildPhase; buildActionMask = 2147483647; files = ({', '.join(f'{b} /* in Sources */' for b in watch_widget_build_files)}); runOnlyForDeploymentPostprocessing = 0; }};"
)
lines.append(
    f"\t\t{ios_widget_sources_phase} /* Sources */ = {{isa = PBXSourcesBuildPhase; buildActionMask = 2147483647; files = ({', '.join(f'{b} /* in Sources */' for b in ios_widget_build_files)}); runOnlyForDeploymentPostprocessing = 0; }};"
)
lines.append(
    f"\t\t{resources_phase} /* Resources */ = {{isa = PBXResourcesBuildPhase; buildActionMask = 2147483647; files = ({', '.join(f'{b} /* in Resources */' for b in res_build_files)}); runOnlyForDeploymentPostprocessing = 0; }};"
)
lines.append(f"\t\t{frameworks_phase} /* Frameworks */ = {{isa = PBXFrameworksBuildPhase; buildActionMask = 2147483647; files = ({fw_core_app} /* SOSMeshCore in Frameworks */, {fw_contracts_app} /* SOSMeshContracts in Frameworks */, {wc_ios_bf} /* WatchConnectivity in Frameworks */); runOnlyForDeploymentPostprocessing = 0; }};")
lines.append(f"\t\t{test_frameworks_phase} /* Frameworks */ = {{isa = PBXFrameworksBuildPhase; buildActionMask = 2147483647; files = ({fw_core_test} /* SOSMeshCore in Frameworks */); runOnlyForDeploymentPostprocessing = 0; }};")
lines.append(
    f"\t\t{watch_frameworks_phase} /* Frameworks */ = {{isa = PBXFrameworksBuildPhase; buildActionMask = 2147483647; files = ({fw_core_watch} /* SOSMeshCore in Frameworks */, {wc_watch_bf} /* WatchConnectivity in Frameworks */); runOnlyForDeploymentPostprocessing = 0; }};"
)
lines.append(
    f"\t\t{watch_widget_frameworks_phase} /* Frameworks */ = {{isa = PBXFrameworksBuildPhase; buildActionMask = 2147483647; files = ({wk_bf} /* WidgetKit in Frameworks */); runOnlyForDeploymentPostprocessing = 0; }};"
)
lines.append(
    f"\t\t{ios_widget_frameworks_phase} /* Frameworks */ = {{isa = PBXFrameworksBuildPhase; buildActionMask = 2147483647; files = ({ios_widget_wk_bf} /* WidgetKit in Frameworks */); runOnlyForDeploymentPostprocessing = 0; }};"
)
lines.append(
    f"\t\t{watch_resources_phase} /* Resources */ = {{isa = PBXResourcesBuildPhase; buildActionMask = 2147483647; files = ({', '.join(f'{b} /* in Resources */' for b in watch_res_build_files) if watch_res_build_files else ''}); runOnlyForDeploymentPostprocessing = 0; }};"
)
lines.append(
    f"\t\t{watch_widget_resources_phase} /* Resources */ = {{isa = PBXResourcesBuildPhase; buildActionMask = 2147483647; files = ({', '.join(f'{b} /* in Resources */' for b in watch_widget_res_build_files) if watch_widget_res_build_files else ''}); runOnlyForDeploymentPostprocessing = 0; }};"
)
lines.append(
    f"\t\t{ios_widget_resources_phase} /* Resources */ = {{isa = PBXResourcesBuildPhase; buildActionMask = 2147483647; files = ({', '.join(f'{b} /* in Resources */' for b in ios_widget_res_build_files) if ios_widget_res_build_files else ''}); runOnlyForDeploymentPostprocessing = 0; }};"
)
lines.append(
    f"\t\t{IOS_WIDGET_EMBED_BUILD_FILE} /* SOSWidget.appex in Embed App Extensions */ = {{isa = PBXBuildFile; fileRef = {ios_widget_prod_ref} /* SOSWidget.appex */; settings = {{ATTRIBUTES = (RemoveHeadersOnCopy, ); }}; }};"
)
lines.append(
    f"\t\t{IOS_WIDGET_EMBED_PHASE} /* Embed App Extensions */ = {{isa = PBXCopyFilesBuildPhase; buildActionMask = 2147483647; dstPath = \"\"; dstSubfolderSpec = 13; files = ({IOS_WIDGET_EMBED_BUILD_FILE} /* SOSWidget.appex in Embed App Extensions */); name = \"Embed App Extensions\"; runOnlyForDeploymentPostprocessing = 0; }};"
)
lines.append(
    f"\t\t{WATCH_WIDGET_EMBED_BUILD_FILE} /* SOSMeshWatchWidgets.appex in Embed App Extensions */ = {{isa = PBXBuildFile; fileRef = {watch_widget_prod_ref} /* SOSMeshWatchWidgets.appex */; settings = {{ATTRIBUTES = (RemoveHeadersOnCopy, ); }}; }};"
)
lines.append(
    f"\t\t{WATCH_WIDGET_EMBED_PHASE} /* Embed App Extensions */ = {{isa = PBXCopyFilesBuildPhase; buildActionMask = 2147483647; dstPath = \"\"; dstSubfolderSpec = 13; files = ({WATCH_WIDGET_EMBED_BUILD_FILE} /* SOSMeshWatchWidgets.appex in Embed App Extensions */); name = \"Embed App Extensions\"; runOnlyForDeploymentPostprocessing = 0; }};"
)
lines.append(
    f"\t\t{fixture_copy_phase} /* Bundle transport fixture */ = {{isa = PBXCopyFilesBuildPhase; buildActionMask = 2147483647; dstPath = \"packages/fixtures/transport\"; dstSubfolderSpec = 7; files = ({', '.join(f'{b} /* in CopyFiles */' for b in fixture_copy_build_files)}); runOnlyForDeploymentPostprocessing = 0; }};"
)

# Targets
app_target = uid(3001)
test_target = uid(3002)
watch_target = uid37(3001)
watch_widget_target = uid37(3002)
ios_widget_target = uid38(3001)
lines.append(
    textwrap.dedent(
        f"""
\t\t{app_target} /* SOSMesh-iOS */ = {{
\t\t\tisa = PBXNativeTarget;
\t\t\tbuildConfigurationList = {uid(4001)} /* Build configuration list for PBXNativeTarget "SOSMesh-iOS" */;
\t\t\tbuildPhases = ({app_sources_phase} /* Sources */, {frameworks_phase} /* Frameworks */, {resources_phase} /* Resources */, {fixture_copy_phase} /* Bundle transport fixture */, {WATCH_EMBED_PHASE} /* Embed Watch Content */, {IOS_WIDGET_EMBED_PHASE} /* Embed App Extensions */);
\t\t\tbuildRules = ();
\t\t\tdependencies = ({WATCH_DEPENDENCY} /* PBXTargetDependency */, {IOS_WIDGET_DEPENDENCY} /* PBXTargetDependency */);
\t\t\tname = "SOSMesh-iOS";
\t\t\tpackageProductDependencies = ({prod_dep_core} /* SOSMeshCore */, {prod_dep_contracts} /* SOSMeshContracts */);
\t\t\tproductName = SOSMesh;
\t\t\tproductReference = {prod_ref} /* SOSMesh.app */;
\t\t\tproductType = "com.apple.product-type.application";
\t\t}};
"""
    ).strip()
)

lines.append(
    textwrap.dedent(
        f"""
\t\t{test_target} /* SOSMeshTests */ = {{
\t\t\tisa = PBXNativeTarget;
\t\t\tbuildConfigurationList = {uid(4002)} /* Build configuration list for PBXNativeTarget "SOSMeshTests" */;
\t\t\tbuildPhases = ({test_sources_phase} /* Sources */, {test_frameworks_phase} /* Frameworks */);
\t\t\tbuildRules = ();
\t\t\tdependencies = ({uid(3101)} /* PBXTargetDependency */);
\t\t\tname = SOSMeshTests;
\t\t\tpackageProductDependencies = ({prod_dep_core} /* SOSMeshCore */);
\t\t\tproductName = SOSMeshTests;
\t\t\tproductReference = {test_prod_ref} /* SOSMeshTests.xctest */;
\t\t\tproductType = "com.apple.product-type.bundle.unit-test";
\t\t}};
"""
    ).strip()
)

lines.append(
    textwrap.dedent(
        f"""
\t\t{watch_target} /* SOSMesh-Watch */ = {{
\t\t\tisa = PBXNativeTarget;
\t\t\tbuildConfigurationList = {uid37(4001)} /* Build configuration list for PBXNativeTarget "SOSMesh-Watch" */;
\t\t\tbuildPhases = ({watch_sources_phase} /* Sources */, {watch_frameworks_phase} /* Frameworks */, {watch_resources_phase} /* Resources */, {WATCH_WIDGET_EMBED_PHASE} /* Embed App Extensions */);
\t\t\tbuildRules = ();
\t\t\tdependencies = ({WATCH_WIDGET_DEPENDENCY} /* PBXTargetDependency */);
\t\t\tname = "SOSMesh-Watch";
\t\t\tpackageProductDependencies = ({prod_dep_core_watch} /* SOSMeshCore */);
\t\t\tproductName = SOSMeshWatch;
\t\t\tproductReference = {watch_prod_ref} /* SOSMeshWatch.app */;
\t\t\tproductType = "com.apple.product-type.application";
\t\t}};
"""
    ).strip()
)

lines.append(
    textwrap.dedent(
        f"""
\t\t{watch_widget_target} /* SOSMeshWatchWidgets */ = {{
\t\t\tisa = PBXNativeTarget;
\t\t\tbuildConfigurationList = {uid37(4002)} /* Build configuration list for PBXNativeTarget "SOSMeshWatchWidgets" */;
\t\t\tbuildPhases = ({watch_widget_sources_phase} /* Sources */, {watch_widget_frameworks_phase} /* Frameworks */, {watch_widget_resources_phase} /* Resources */);
\t\t\tbuildRules = ();
\t\t\tdependencies = ();
\t\t\tname = "SOSMeshWatchWidgets";
\t\t\tproductName = SOSMeshWatchWidgets;
\t\t\tproductReference = {watch_widget_prod_ref} /* SOSMeshWatchWidgets.appex */;
\t\t\tproductType = "com.apple.product-type.app-extension";
\t\t}};
"""
    ).strip()
)

lines.append(
    textwrap.dedent(
        f"""
\t\t{ios_widget_target} /* SOSWidget */ = {{
\t\t\tisa = PBXNativeTarget;
\t\t\tbuildConfigurationList = {uid38(4001)} /* Build configuration list for PBXNativeTarget "SOSWidget" */;
\t\t\tbuildPhases = ({ios_widget_sources_phase} /* Sources */, {ios_widget_frameworks_phase} /* Frameworks */, {ios_widget_resources_phase} /* Resources */);
\t\t\tbuildRules = ();
\t\t\tdependencies = ();
\t\t\tname = SOSWidget;
\t\t\tproductName = SOSWidget;
\t\t\tproductReference = {ios_widget_prod_ref} /* SOSWidget.appex */;
\t\t\tproductType = "com.apple.product-type.app-extension";
\t\t}};
"""
    ).strip()
)

proj_uid = uid(2001)
lines.append(
    textwrap.dedent(
        f"""
\t\t{proj_uid} /* Project object */ = {{
\t\t\tisa = PBXProject;
\t\t\tattributes = {{ LastSwiftUpdateCheck = 1500; LastUpgradeCheck = 1500; }};
\t\t\tbuildConfigurationList = {uid(4000)} /* Build configuration list for PBXProject "SOSMesh" */;
\t\t\tcompatibilityVersion = "Xcode 14.0";
\t\t\tdevelopmentRegion = en;
\t\t\thasScannedForEncodings = 0;
\t\t\tknownRegions = (en, tr, Base);
\t\t\tmainGroup = {main_group};
\t\t\tpackageReferences = ({pkg_core} /* SOSMeshCore */, {pkg_contracts} /* contracts-swift */);
\t\t\tproductRefGroup = {products_group} /* Products */;
\t\t\tprojectDirPath = "";
\t\t\tprojectRoot = "";
\t\t\ttargets = ({app_target} /* SOSMesh-iOS */, {test_target} /* SOSMeshTests */, {watch_target} /* SOSMesh-Watch */, {watch_widget_target} /* SOSMeshWatchWidgets */, {ios_widget_target} /* SOSWidget */);
\t\t}};
"""
    ).strip()
)

dep_uid = uid(3101)
lines.append(f"\t\t{dep_uid} /* PBXTargetDependency */ = {{isa = PBXTargetDependency; target = {app_target} /* SOSMesh-iOS */; targetProxy = {uid(3102)} /* PBXContainerItemProxy */; }};")
lines.append(
    f"\t\t{uid(3102)} /* PBXContainerItemProxy */ = {{isa = PBXContainerItemProxy; containerPortal = {proj_uid} /* Project */; proxyType = 1; remoteGlobalIDString = {app_target}; remoteInfo = \"SOSMesh-iOS\"; }};"
)
lines.append(
    f"\t\t{IOS_WIDGET_DEPENDENCY} /* PBXTargetDependency */ = {{isa = PBXTargetDependency; target = {ios_widget_target} /* SOSWidget */; targetProxy = {IOS_WIDGET_DEPENDENCY_PROXY} /* PBXContainerItemProxy */; }};"
)
lines.append(
    f"\t\t{IOS_WIDGET_DEPENDENCY_PROXY} /* PBXContainerItemProxy */ = {{isa = PBXContainerItemProxy; containerPortal = {proj_uid} /* Project object */; proxyType = 1; remoteGlobalIDString = {ios_widget_target}; remoteInfo = SOSWidget; }};"
)
lines.append(
    f"\t\t{WATCH_WIDGET_DEPENDENCY} /* PBXTargetDependency */ = {{isa = PBXTargetDependency; target = {watch_widget_target} /* SOSMeshWatchWidgets */; targetProxy = {WATCH_WIDGET_DEPENDENCY_PROXY} /* PBXContainerItemProxy */; }};"
)
lines.append(
    f"\t\t{WATCH_WIDGET_DEPENDENCY_PROXY} /* PBXContainerItemProxy */ = {{isa = PBXContainerItemProxy; containerPortal = {proj_uid} /* Project object */; proxyType = 1; remoteGlobalIDString = {watch_widget_target}; remoteInfo = SOSMeshWatchWidgets; }};"
)

# Configurations
def build_settings(
    target_name: str,
    bundle_id: str,
    info_plist: str | None = None,
    test: bool = False,
    release: bool = False,
) -> str:
    settings = [
        "SDKROOT = iphoneos;",
        "SWIFT_VERSION = 5.0;",
        "IPHONEOS_DEPLOYMENT_TARGET = 17.0;",
        "TARGETED_DEVICE_FAMILY = 1;",
        "SUPPORTED_PLATFORMS = \"iphoneos iphonesimulator\";",
        "SUPPORTS_MACCATALYST = NO;",
        '"EXCLUDED_ARCHS[sdk=iphonesimulator*]" = x86_64;',
        "ONLY_ACTIVE_ARCH = YES;",
        "PRODUCT_NAME = " + ("SOSMeshTests" if test else "SOSMesh") + ";",
        "PRODUCT_BUNDLE_IDENTIFIER = "
        + ('com.suleymantarsuslu.sosmesh.tests' if test else '"$(SOSMESH_BUNDLE_ID_IOS)"')
        + ";",
        "CODE_SIGNING_ALLOWED = NO;",
        "CODE_SIGNING_REQUIRED = NO;",
        "MARKETING_VERSION = 1.0.0;",
        "CURRENT_PROJECT_VERSION = 1;",
    ]
    if test:
        settings.append("GENERATE_INFOPLIST_FILE = YES;")
        settings.append("BUNDLE_LOADER = \"$(TEST_HOST)\";")
        settings.append(
            "TEST_HOST = \"$(BUILT_PRODUCTS_DIR)/SOSMesh.app/$(BUNDLE_EXECUTABLE_FOLDER_PATH)/SOSMesh\";"
        )
    else:
        settings.append(f"INFOPLIST_FILE = {info_plist};")
        settings.append("CODE_SIGN_ENTITLEMENTS = SOSMesh/SOSMesh.entitlements;")
        settings.append("ASSETCATALOG_COMPILER_APPICON_NAME = AppIcon;")
        settings.append("LD_RUNPATH_SEARCH_PATHS = \"$(inherited) @executable_path/Frameworks\";")
    if release and not test:
        settings.append("SWIFT_OPTIMIZATION_LEVEL = -O;")
        settings.append("DEBUG_INFORMATION_FORMAT = dwarf-with-dsym;")
        settings.append("ENABLE_NS_ASSERTIONS = NO;")
    return "\n\t\t\t\t" + "\n\t\t\t\t".join(settings)


def watch_build_settings(bundle_id: str, info_plist: str, product_name: str, extension: bool = False) -> str:
    settings = [
        "SDKROOT = watchos;",
        "SWIFT_VERSION = 5.0;",
        "WATCHOS_DEPLOYMENT_TARGET = 10.0;",
        "TARGETED_DEVICE_FAMILY = 4;",
        'SUPPORTED_PLATFORMS = "watchos watchsimulator";',
        "ONLY_ACTIVE_ARCH = YES;",
        f"PRODUCT_NAME = {product_name};",
        "PRODUCT_BUNDLE_IDENTIFIER = "
        + ('"$(SOSMESH_BUNDLE_ID_WIDGETS)"' if extension else '"$(SOSMESH_BUNDLE_ID_WATCH)"')
        + ";",
        "CODE_SIGNING_ALLOWED = NO;",
        "CODE_SIGNING_REQUIRED = NO;",
        f"INFOPLIST_FILE = {info_plist};",
        "LD_RUNPATH_SEARCH_PATHS = \"$(inherited) @executable_path/Frameworks\";",
    ]
    if extension:
        settings.append("SKIP_INSTALL = YES;")
        settings.append("APPLICATION_EXTENSION_API_ONLY = YES;")
    return "\n\t\t\t\t" + "\n\t\t\t\t".join(settings)


def config_list(list_id, name, target_debug, target_release):
    lines.append(f"\t\t{list_id} /* Build configuration list for {name} */ = {{")
    lines.append("\t\t\tisa = XCConfigurationList;")
    lines.append("\t\t\tbuildConfigurations = (")
    lines.append(f"\t\t\t\t{target_debug} /* Debug */,")
    lines.append(f"\t\t\t\t{target_release} /* Release */,")
    lines.append("\t\t\t);")
    lines.append("\t\t\tdefaultConfigurationIsVisible = 0;")
    lines.append("\t\t\tdefaultConfigurationName = Release;")
    lines.append("\t\t};")


proj_debug = uid(4200)
proj_release = uid(4201)
PROJ_SHARED_SETTINGS = (
    "\n\t\t\t\tSDKROOT = iphoneos;"
    "\n\t\t\t\tIPHONEOS_DEPLOYMENT_TARGET = 17.0;"
    "\n\t\t\t\tSUPPORTED_PLATFORMS = \"iphoneos iphonesimulator\";"
    "\n\t\t\t\tSUPPORTS_MACCATALYST = NO;"
    '\n\t\t\t\t"EXCLUDED_ARCHS[sdk=iphonesimulator*]" = x86_64;'
    "\n\t\t\t\tONLY_ACTIVE_ARCH = YES;"
)
PROD_BUNDLE_VARS = (
    "\n\t\t\t\tSOSMESH_BUNDLE_ID_IOS = com.suleymantarsuslu.sosmesh;"
    "\n\t\t\t\tSOSMESH_BUNDLE_ID_WATCH = com.suleymantarsuslu.sosmesh.watchkitapp;"
    "\n\t\t\t\tSOSMESH_BUNDLE_ID_WIDGETS = com.suleymantarsuslu.sosmesh.watchkitapp.widgets;"
    "\n\t\t\t\tSOSMESH_BUNDLE_ID_IOS_WIDGET = com.suleymantarsuslu.sosmesh.SOSWidget;"
)
lines.append(
    f"\t\t{proj_debug} /* Debug */ = {{isa = XCBuildConfiguration; buildSettings = {{"
    f"{PROJ_SHARED_SETTINGS}{PROD_BUNDLE_VARS}"
    f"\n\t\t\t}}; name = Debug; }};"
)
lines.append(
    f"\t\t{proj_release} /* Release */ = {{isa = XCBuildConfiguration; "
    f"baseConfigurationReference = {release_xcconfig_ref} /* {release_xcconfig_name} */; "
    f"buildSettings = {{"
    f"{PROJ_SHARED_SETTINGS}"
    f"\n\t\t\t}}; name = Release; }};"
)
config_list(uid(4000), 'PBXProject "SOSMesh"', proj_debug, proj_release)

app_debug = uid(4210)
app_release = uid(4211)
for cfg_id, cfg_name, rel in [(app_debug, "Debug", False), (app_release, "Release", True)]:
    lines.append(
        f"\t\t{cfg_id} /* {cfg_name} */ = {{isa = XCBuildConfiguration; buildSettings = {{{build_settings('SOSMesh-iOS', 'com.suleymantarsuslu.sosmesh', 'SOSMesh/Info.plist', release=rel)}\n\t\t\t}}; name = {cfg_name}; }};"
    )
config_list(uid(4001), 'PBXNativeTarget "SOSMesh-iOS"', app_debug, app_release)

test_debug = uid(4220)
test_release = uid(4221)
for cfg_id, cfg_name in [(test_debug, "Debug"), (test_release, "Release")]:
    lines.append(
        f"\t\t{cfg_id} /* {cfg_name} */ = {{isa = XCBuildConfiguration; buildSettings = {{{build_settings('SOSMeshTests', 'com.suleymantarsuslu.sosmesh.tests', test=True)}\n\t\t\t}}; name = {cfg_name}; }};"
    )
config_list(uid(4002), 'PBXNativeTarget "SOSMeshTests"', test_debug, test_release)

watch_debug = uid37(4210)
watch_release = uid37(4211)
for cfg_id, cfg_name in [(watch_debug, "Debug"), (watch_release, "Release")]:
    lines.append(
        f"\t\t{cfg_id} /* {cfg_name} */ = {{isa = XCBuildConfiguration; buildSettings = {{{watch_build_settings('com.suleymantarsuslu.sosmesh.watchkitapp', '../watchos/SOSMeshWatch/Info.plist', 'SOSMeshWatch')}\n\t\t\t}}; name = {cfg_name}; }};"
    )
config_list(uid37(4001), 'PBXNativeTarget "SOSMesh-Watch"', watch_debug, watch_release)

watch_widget_debug = uid37(4220)
watch_widget_release = uid37(4221)
for cfg_id, cfg_name in [(watch_widget_debug, "Debug"), (watch_widget_release, "Release")]:
    lines.append(
        f"\t\t{cfg_id} /* {cfg_name} */ = {{isa = XCBuildConfiguration; buildSettings = {{{watch_build_settings('com.suleymantarsuslu.sosmesh.watchkitapp.widgets', '../watchos/SOSMeshWatchWidgets/Info.plist', 'SOSMeshWatchWidgets', extension=True)}\n\t\t\t}}; name = {cfg_name}; }};"
    )
config_list(uid37(4002), 'PBXNativeTarget "SOSMeshWatchWidgets"', watch_widget_debug, watch_widget_release)

def ios_widget_build_settings() -> str:
    settings = [
        "SDKROOT = iphoneos;",
        "SWIFT_VERSION = 5.0;",
        "IPHONEOS_DEPLOYMENT_TARGET = 17.0;",
        "TARGETED_DEVICE_FAMILY = 1;",
        'SUPPORTED_PLATFORMS = "iphoneos iphonesimulator";',
        "SUPPORTS_MACCATALYST = NO;",
        '"EXCLUDED_ARCHS[sdk=iphonesimulator*]" = x86_64;',
        "ONLY_ACTIVE_ARCH = YES;",
        "PRODUCT_NAME = SOSWidget;",
        'PRODUCT_BUNDLE_IDENTIFIER = "$(SOSMESH_BUNDLE_ID_IOS_WIDGET)";',
        "CODE_SIGNING_ALLOWED = NO;",
        "CODE_SIGNING_REQUIRED = NO;",
        "MARKETING_VERSION = 1.0.0;",
        "CURRENT_PROJECT_VERSION = 1;",
        "INFOPLIST_FILE = SOSWidget/Info.plist;",
        'LD_RUNPATH_SEARCH_PATHS = "$(inherited) @executable_path/Frameworks @executable_path/../../Frameworks";',
        "SKIP_INSTALL = YES;",
        "APPLICATION_EXTENSION_API_ONLY = YES;",
    ]
    return "\n\t\t\t\t" + "\n\t\t\t\t".join(settings)


ios_widget_debug = uid38(4220)
ios_widget_release = uid38(4221)
for cfg_id, cfg_name in [(ios_widget_debug, "Debug"), (ios_widget_release, "Release")]:
    lines.append(
        f"\t\t{cfg_id} /* {cfg_name} */ = {{isa = XCBuildConfiguration; buildSettings = {{{ios_widget_build_settings()}\n\t\t\t}}; name = {cfg_name}; }};"
    )
config_list(uid38(4001), 'PBXNativeTarget "SOSWidget"', ios_widget_debug, ios_widget_release)

lines.append("\t};")
lines.append(f"\trootObject = {proj_uid} /* Project object */;")
lines.append("}")

# --- Watch embedding + automatic signing (team YB93KNBFT8) -------------------
SIGNING = "\n\t\t\t\tDEVELOPMENT_TEAM = YB93KNBFT8;\n\t\t\t\tCODE_SIGN_STYLE = Automatic;"


def _sub(text, old, new, count=None):
    assert old in text, f"anchor not found: {old[:60]}"
    return text.replace(old, new) if count is None else text.replace(old, new, count)


def apply_watch_embedding(text):
    """Embed SOSMeshWatch.app in SOSMesh-iOS (Watch/) and set signing settings."""
    text = _sub(text, 'PRODUCT_BUNDLE_IDENTIFIER = "$(SOSMESH_BUNDLE_ID_WIDGETS)";',
                'PRODUCT_BUNDLE_IDENTIFIER = "$(SOSMESH_BUNDLE_ID_WIDGETS)";' + SIGNING)
    text = _sub(text, 'PRODUCT_BUNDLE_IDENTIFIER = "$(SOSMESH_BUNDLE_ID_WATCH)";',
                'PRODUCT_BUNDLE_IDENTIFIER = "$(SOSMESH_BUNDLE_ID_WATCH)";' + SIGNING + "\n\t\t\t\tSKIP_INSTALL = YES;")
    text = _sub(text, 'PRODUCT_BUNDLE_IDENTIFIER = "$(SOSMESH_BUNDLE_ID_IOS_WIDGET)";',
                'PRODUCT_BUNDLE_IDENTIFIER = "$(SOSMESH_BUNDLE_ID_IOS_WIDGET)";' + SIGNING)
    text = _sub(text, 'PRODUCT_BUNDLE_IDENTIFIER = "$(SOSMESH_BUNDLE_ID_IOS)";',
                'PRODUCT_BUNDLE_IDENTIFIER = "$(SOSMESH_BUNDLE_ID_IOS)";' + SIGNING)
    text = _sub(text, f"\t\t{fixture_copy_build_files[0]} /* ",
                f"\t\t{WATCH_EMBED_BUILD_FILE} /* SOSMeshWatch.app in Embed Watch Content */ = {{isa = PBXBuildFile; fileRef = {watch_prod_ref} /* SOSMeshWatch.app */; settings = {{ATTRIBUTES = (RemoveHeadersOnCopy, ); }}; }};\n\t\t{fixture_copy_build_files[0]} /* ", 1)
    text = _sub(text, f"\t\t{fixture_copy_phase} /* Bundle transport fixture */ = {{",
                f"\t\t{WATCH_EMBED_PHASE} /* Embed Watch Content */ = {{isa = PBXCopyFilesBuildPhase; buildActionMask = 2147483647; dstPath = \"$(CONTENTS_FOLDER_PATH)/Watch\"; dstSubfolderSpec = 16; files = ({WATCH_EMBED_BUILD_FILE} /* SOSMeshWatch.app in Embed Watch Content */); name = \"Embed Watch Content\"; runOnlyForDeploymentPostprocessing = 0; }};\n\t\t{fixture_copy_phase} /* Bundle transport fixture */ = {{", 1)
    text = _sub(text, f"\t\t{dep_uid} /* PBXTargetDependency */ = {{",
                f"\t\t{WATCH_DEPENDENCY} /* PBXTargetDependency */ = {{isa = PBXTargetDependency; target = {watch_target} /* SOSMesh-Watch */; targetProxy = {WATCH_DEPENDENCY_PROXY} /* PBXContainerItemProxy */; }};\n\t\t{WATCH_DEPENDENCY_PROXY} /* PBXContainerItemProxy */ = {{isa = PBXContainerItemProxy; containerPortal = {proj_uid} /* Project object */; proxyType = 1; remoteGlobalIDString = {watch_target}; remoteInfo = \"SOSMesh-Watch\"; }};\n\t\t{dep_uid} /* PBXTargetDependency */ = {{", 1)
    return text


PROJ.write_text(apply_watch_embedding("\n".join(lines) + "\n"))
print(f"Wrote {PROJ}")

# Same rule as verify-xcodeproj-source-paths.py: only Sources phases attached
# to a PBXNativeTarget count as "in a target". Unattached phases FAIL.
def run_written_project_check() -> None:
    import importlib.util

    verifier = Path(__file__).resolve().parent / "verify-xcodeproj-source-paths.py"
    spec = importlib.util.spec_from_file_location("verify_xcodeproj_source_paths", verifier)
    if spec is None or spec.loader is None:
        raise SystemExit(f"FAIL: cannot load {verifier}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    rc = mod.main()
    if rc != 0:
        raise SystemExit(rc)


run_written_project_check()
