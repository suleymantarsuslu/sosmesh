#!/usr/bin/env python3
"""Verify Xcode project Swift file references and source-tree completeness.

1) Every Swift PBXFileReference in SOSMesh.xcodeproj resolves to an on-disk file.
2) Every .swift file under the app/widget/watch source trees is in a
   PBXSourcesBuildPhase attached to some PBXNativeTarget's buildPhases list.
   A Sources phase that is not attached to any target does not count; files
   in such a phase cause FAIL.

Intentionally excluded trees (not globbed; documented so new files are not
silently dropped):
  - SOSMeshCore/: Swift package targets SOSMeshCore and SOSMeshCoreTests are
    declared in SOSMeshCore/Package.swift, not in the Xcode generator lists.
  - SOSMeshTests/: Xcode unit-test target membership is the curated
    TEST_SOURCES list in generate-xcodeproj.py, not a folder glob.
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PBX = ROOT / "SOSMesh.xcodeproj" / "project.pbxproj"
OBJECT_ID_RE = re.compile(r"A[A-Z0-9]+")

# Paths relative to apps/ios.
SOURCE_SWIFT_TREES = [
    "SOSMesh",
    "CoreBLE",
    "SOSWidget",
    "../watchos/SOSMeshWatch",
    "../watchos/SOSMeshWatchWidgets",
]

EXCLUDED_SWIFT_TREES = {
    "SOSMeshCore": (
        "Swift package: SOSMeshCore and SOSMeshCoreTests targets live in "
        "SOSMeshCore/Package.swift, not in this Xcode project file lists."
    ),
    "SOSMeshTests": (
        "Xcode unit-test target membership is the curated TEST_SOURCES list "
        "in generate-xcodeproj.py, not a folder glob."
    ),
}


def parse_objects(text: str) -> dict[str, dict]:
    objects: dict[str, dict] = {}
    pattern = re.compile(
        r"\t\t(A[A-Z0-9]+)(?: /\* [^*]+ \*/)? = \{([^}]+)\};",
        re.MULTILINE,
    )
    for match in pattern.finditer(text):
        oid, body = match.groups()
        isa_m = re.search(r"isa = (\w+);", body)
        if not isa_m:
            continue
        isa = isa_m.group(1)
        path_m = re.search(r"path = ([^;]+);", body)
        path = path_m.group(1).strip().strip('"') if path_m else None
        source_m = re.search(r"sourceTree = ([^;]+);", body)
        source_tree = source_m.group(1).strip().strip('"') if source_m else "<group>"
        children_m = re.search(r"children = \(([^)]*)\);", body, re.DOTALL)
        children: list[str] = []
        if children_m:
            children = OBJECT_ID_RE.findall(children_m.group(1))
        file_ref_m = re.search(r"fileRef = (A[A-Z0-9]+)", body)
        files_m = re.search(r"files = \(([^)]*)\);", body, re.DOTALL)
        files: list[str] = []
        if files_m:
            files = OBJECT_ID_RE.findall(files_m.group(1))
        objects[oid] = {
            "isa": isa,
            "path": path,
            "sourceTree": source_tree,
            "children": children,
            "fileRef": file_ref_m.group(1) if file_ref_m else None,
            "files": files,
        }
    return objects


def native_target_build_phases(text: str) -> dict[str, list[str]]:
    """Map each PBXNativeTarget id to the phase ids in its buildPhases list.

    Target object headers in this generated pbxproj may have no leading tabs
    (textwrap.dedent). Match the nearest `ID /* name */ = {` header before
    each `isa = PBXNativeTarget;` line, then read buildPhases up to the
    closing `};` on its own line so earlier targets are not overwritten.
    """
    targets: dict[str, list[str]] = {}
    header_re = re.compile(
        r"^[ \t]*(A[A-Z0-9]+)(?: /\* [^*]+ \*/)? = \{\s*$",
        re.MULTILINE,
    )
    for isa_m in re.finditer(r"^[ \t]*isa = PBXNativeTarget;\s*$", text, re.MULTILINE):
        before = text[: isa_m.start()]
        header = None
        for header in header_re.finditer(before):
            pass
        if header is None:
            continue
        oid = header.group(1)
        after = text[isa_m.start() :]
        end_m = re.search(r"\n[ \t]*\};\s*(?:\n|$)", after)
        body = after if end_m is None else after[: end_m.start()]
        phases_m = re.search(r"buildPhases = \(([^)]*)\);", body, re.DOTALL)
        targets[oid] = OBJECT_ID_RE.findall(phases_m.group(1)) if phases_m else []
    return targets


def build_parent_map(objects: dict[str, dict]) -> dict[str, str]:
    parents: dict[str, str] = {}
    for oid, obj in objects.items():
        for child in obj.get("children", []):
            parents[child] = oid
    return parents


def resolve_file_path(file_id: str, objects: dict[str, dict], parents: dict[str, str]) -> Path | None:
    obj = objects.get(file_id)
    if not obj or obj["isa"] != "PBXFileReference":
        return None
    if not obj["path"] or not obj["path"].endswith(".swift"):
        return None

    if obj["sourceTree"] == "SOURCE_ROOT":
        return ROOT / obj["path"]

    parts: list[str] = [obj["path"]]
    current = parents.get(file_id)
    while current:
        group = objects.get(current)
        if not group or group["isa"] != "PBXGroup":
            break
        if group.get("path"):
            parts.insert(0, group["path"])
        current = parents.get(current)
    return ROOT / Path(*parts)


def rel_to_root(path: Path) -> str:
    return Path(os.path.relpath(path, ROOT)).as_posix()


def swift_paths_in_phase(phase_id: str, objects: dict[str, dict], parents: dict[str, str]) -> list[str]:
    obj = objects.get(phase_id)
    if not obj or obj["isa"] != "PBXSourcesBuildPhase":
        return []
    paths: list[str] = []
    for build_file_id in obj["files"]:
        build_file = objects.get(build_file_id)
        if not build_file or build_file["isa"] != "PBXBuildFile":
            continue
        file_ref = build_file.get("fileRef")
        if not file_ref:
            continue
        resolved = resolve_file_path(file_ref, objects, parents)
        if resolved is None:
            continue
        paths.append(rel_to_root(resolved))
    return paths


def target_attached_source_phases(text: str, objects: dict[str, dict]) -> set[str]:
    attached: set[str] = set()
    for _target_id, phase_ids in native_target_build_phases(text).items():
        for phase_id in phase_ids:
            obj = objects.get(phase_id)
            if obj and obj["isa"] == "PBXSourcesBuildPhase":
                attached.add(phase_id)
    return attached


def swift_files_in_target_source_phases(
    text: str, objects: dict[str, dict], parents: dict[str, str]
) -> tuple[set[str], dict[str, list[str]]]:
    """Return (paths in attached Sources phases, orphan phase id -> paths)."""
    attached = target_attached_source_phases(text, objects)
    in_targets: set[str] = set()
    orphans: dict[str, list[str]] = {}
    for oid, obj in objects.items():
        if obj["isa"] != "PBXSourcesBuildPhase":
            continue
        paths = swift_paths_in_phase(oid, objects, parents)
        if oid in attached:
            in_targets.update(paths)
        else:
            orphans[oid] = paths
    return in_targets, orphans


def main() -> int:
    text = PBX.read_text(encoding="utf-8")
    objects = parse_objects(text)
    parents = build_parent_map(objects)

    missing: list[str] = []
    checked: list[str] = []
    for oid, obj in objects.items():
        if obj["isa"] != "PBXFileReference":
            continue
        resolved = resolve_file_path(oid, objects, parents)
        if resolved is None:
            continue
        rel = rel_to_root(resolved)
        checked.append(rel)
        if not resolved.is_file():
            missing.append(rel)

    checked.sort()
    print(f"Checked {len(checked)} Swift file reference(s) under {ROOT}")
    for path in checked:
        status = "OK" if (ROOT / path).is_file() else "MISSING"
        print(f"  [{status}] {path}")

    if missing:
        print(f"\nFAIL: {len(missing)} missing file(s)", file=sys.stderr)
        return 1
    print("\nOK: all Swift PBXFileReference paths exist on disk")

    if not native_target_build_phases(text):
        print("FAIL: no PBXNativeTarget buildPhases lists found in the project", file=sys.stderr)
        return 1

    in_targets, orphans = swift_files_in_target_source_phases(text, objects, parents)
    if orphans:
        print(
            f"\nFAIL: {len(orphans)} PBXSourcesBuildPhase(s) are not in any "
            f"PBXNativeTarget buildPhases list:",
            file=sys.stderr,
        )
        for phase_id, paths in sorted(orphans.items()):
            print(f"  {phase_id}", file=sys.stderr)
            if paths:
                for item in paths:
                    print(f"    - {item}", file=sys.stderr)
            else:
                print("    (no Swift files in this unattached phase)", file=sys.stderr)
        return 1

    unlisted: list[str] = []
    for tree in SOURCE_SWIFT_TREES:
        root = ROOT / tree
        if not root.is_dir():
            print(f"FAIL: source tree does not exist: {tree}", file=sys.stderr)
            return 1
        for path in sorted(root.rglob("*.swift")):
            rel = rel_to_root(path)
            if rel not in in_targets:
                unlisted.append(rel)

    print("\nExplicitly excluded trees (not required to be Xcode generator sources):")
    for name, reason in EXCLUDED_SWIFT_TREES.items():
        print(f"  {name}: {reason}")
        excluded_dir = ROOT / name
        if excluded_dir.is_dir():
            leftover = sorted(
                rel_to_root(p)
                for p in excluded_dir.rglob("*.swift")
                if rel_to_root(p) not in in_targets
            )
            for item in leftover:
                print(f"    - {item}")

    if unlisted:
        print(
            f"\nFAIL: {len(unlisted)} source-tree Swift file(s) not in a "
            f"target-attached Sources phase:",
            file=sys.stderr,
        )
        for item in unlisted:
            print(f"  {item}", file=sys.stderr)
        return 1

    print("\nOK: every source-tree Swift file is in a target-attached Sources phase")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
