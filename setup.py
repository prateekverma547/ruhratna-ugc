#!/usr/bin/env python3
"""One-time setup for the Ruhratna UGC pipeline.

Run once after `git clone`:

    python3 setup.py

Does three things:
  1. Prompts for a Gemini API key and writes it to .env (chmod 600).
  2. Installs the Python packages the scripts depend on into the current
     interpreter (`sys.executable`).
  3. Copies the bundled skills/ folder into ~/.claude/skills/ so Claude Code
     can load them.

Running it a second time is safe — existing .env is preserved, pip is a
no-op for already-installed packages, and skills are refreshed to match
the bundled copies.
"""

from __future__ import annotations

import getpass
import shutil
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent
ENV_FILE = PROJECT / ".env"
BUNDLED_SKILLS = PROJECT / "skills"
USER_SKILLS = Path.home() / ".claude" / "skills"

REQUIRED_PACKAGES = [
    "google-genai",
    "requests",
    "beautifulsoup4",
    "lxml",
    "pillow",
    "python-dotenv",
    "urllib3<2",  # keeps requests usable on macOS system Python (LibreSSL)
]


def banner(text: str) -> None:
    line = "=" * 60
    print(f"\n{line}\n{text}\n{line}")


def ensure_env() -> None:
    banner("1/3  .env")
    if ENV_FILE.exists():
        print(f"     .env already exists at {ENV_FILE} — keeping it.")
        return

    print("     .env not found. Your Gemini API key will be stored locally.")
    print("     Get one at https://aistudio.google.com/apikey")
    key = getpass.getpass("     GEMINI_API_KEY (hidden): ").strip()
    if not key:
        raise SystemExit("     No key entered — aborting setup.")

    ENV_FILE.write_text(f'GEMINI_API_KEY="{key}"\n', encoding="utf-8")
    try:
        ENV_FILE.chmod(0o600)
    except OSError:
        pass  # Windows / restrictive FS — not fatal
    print(f"     Wrote {ENV_FILE.name} (chmod 600 where supported)")


def install_packages() -> None:
    banner("2/3  Python packages")
    print(f"     Interpreter: {sys.executable}")
    print(f"     Installing:  {', '.join(REQUIRED_PACKAGES)}")
    cmd = [sys.executable, "-m", "pip", "install", "--upgrade", *REQUIRED_PACKAGES]
    subprocess.check_call(cmd)


def install_skills() -> None:
    banner("3/3  Claude Code skills")
    if not BUNDLED_SKILLS.exists():
        raise SystemExit(f"     Bundled skills folder missing: {BUNDLED_SKILLS}")

    USER_SKILLS.mkdir(parents=True, exist_ok=True)
    copied: list[str] = []
    for skill_dir in sorted(BUNDLED_SKILLS.iterdir()):
        if not skill_dir.is_dir():
            continue
        dest = USER_SKILLS / skill_dir.name
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(skill_dir, dest)
        copied.append(skill_dir.name)

    print(f"     Installed to: {USER_SKILLS}")
    for name in copied:
        print(f"       - {name}")


def main() -> int:
    if sys.version_info < (3, 9):
        sys.exit("Requires Python 3.9+; found " + sys.version.split()[0])

    print("Ruhratna UGC pipeline — setup")
    ensure_env()
    install_packages()
    install_skills()

    banner("Done")
    print("     Open this folder in Claude Code and give it a Ruhratna")
    print("     product URL. CLAUDE.md will be auto-loaded and drive the flow.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
