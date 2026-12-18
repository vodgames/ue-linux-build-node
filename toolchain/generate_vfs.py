#!/usr/bin/env python3
import argparse
import json
import os
import sys
from pathlib import Path


def scan_directory(dir_path: Path, ancestors: set[Path]) -> tuple[list[dict], int]:
    selected: dict[str, os.DirEntry] = {}

    with os.scandir(dir_path) as it:
        for entry in it:
            key = entry.name.lower()
            existing = selected.get(key)
            if existing is None or (existing.is_symlink() and not entry.is_symlink()):
                selected[key] = entry

    contents: list[dict] = []
    file_count = 0

    for key in sorted(selected):
        entry = selected[key]
        real_path = Path(os.path.realpath(entry.path))

        if real_path.is_dir():
            if real_path in ancestors:
                continue
            sub_contents, sub_count = scan_directory(real_path, ancestors | {real_path})
            contents.append({
                "type": "directory",
                "name": entry.name,
                "contents": sub_contents,
            })
            file_count += sub_count
        elif real_path.is_file():
            contents.append({
                "type": "file",
                "name": entry.name,
                "external-contents": str(real_path),
            })
            file_count += 1

    return contents, file_count


def main() -> int:
    default_root = os.environ.get("UE_XWIN_ROOT", "/opt/xwin")

    parser = argparse.ArgumentParser(
        description="Génère un VFS Overlay Clang insensible à la casse pour xwin."
    )
    parser.add_argument(
        "--xwin-root",
        type=Path,
        default=Path(default_root),
        help="Chemin du sysroot xwin (défaut: $UE_XWIN_ROOT ou /opt/xwin)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Chemin du fichier vfs.yaml de sortie (défaut: <xwin-root>/vfs.yaml)",
    )
    args = parser.parse_args()

    xwin_root = args.xwin_root.resolve()
    output_path = args.output.resolve() if args.output else xwin_root / "vfs.yaml"

    include_roots = [
        xwin_root / "crt" / "include",
        xwin_root / "sdk" / "include",
        xwin_root / "crt" / "lib",
        xwin_root / "sdk" / "lib",
    ]

    roots: list[dict] = []
    total_files = 0

    for root_dir in include_roots:
        if not root_dir.is_dir():
            print(f"Dossier introuvable, ignoré : {root_dir}", file=sys.stderr)
            continue
        contents, count = scan_directory(root_dir, {root_dir.resolve()})
        roots.append({
            "type": "directory",
            "name": str(root_dir),
            "contents": contents,
        })
        total_files += count

    if not roots:
        print(
            f"Aucun dossier include trouvé dans {xwin_root}. "
            "Lance d'abord scripts/01-setup-sysroot.sh (xwin splat).",
            file=sys.stderr,
        )
        return 1

    vfs = {
        "version": 0,
        "case-sensitive": False,
        "use-external-names": True,
        "roots": roots,
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="\n") as f:
        json.dump(vfs, f, indent=2)
        f.write("\n")

    print(f"VFS généré : {output_path} ({total_files} headers indexés)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())