"""Build a deterministic Agensi Skill ZIP from an audited Git revision."""

import argparse
import hashlib
from pathlib import Path
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent.parent
ENTRIES = {
    "SKILL.md": "SKILL.md",
    "LICENSE": "LICENSE",
    "NOTICE.md": "NOTICE.md",
    "references/native-pi/README.md": "references/native-pi/README.md",
    "references/native-pi/btw.ts.txt": "extensions/btw.ts",
}


def git_bytes(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new output ZIP; must not already exist")
    parser.add_argument("--revision", default="HEAD", help="commit to package (default: HEAD)")
    args = parser.parse_args()
    commit = git_bytes("rev-parse", "--verify", "--end-of-options", args.revision + "^{commit}").decode().strip()
    contents = {dest: git_bytes("show", commit + ":" + src) for dest, src in ENTRIES.items()}

    with args.output.open("xb") as output:
        with ZipFile(output, "w") as archive:
            for name, data in contents.items():
                info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                archive.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)

    with ZipFile(args.output) as archive:
        if (archive.namelist() != list(contents) or archive.testzip() is not None
                or any(archive.read(name) != data for name, data in contents.items())):
            raise SystemExit("archive verification failed")
    print(f"{commit}  {hashlib.sha256(args.output.read_bytes()).hexdigest()}  {args.output}")


if __name__ == "__main__":
    main()
