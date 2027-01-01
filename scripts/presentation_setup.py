"""Prepare the local presentation environment without Docker or Windows policy changes."""

import argparse
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def run(args):
    subprocess.run(args, cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--python", type=Path, help="Reuse an existing dedicated Python environment"
    )
    args = parser.parse_args()
    npm = shutil.which("npm.cmd") or shutil.which("npm")
    if not npm:
        raise SystemExit("Install Node.js 22 (npm) before running setup.")
    if args.python:
        python = args.python.resolve(strict=True)
    else:
        env = ROOT / ".tools" / "presentation-venv"
        python = env / (
            "Scripts/python.exe" if sys.platform == "win32" else "bin/python"
        )
        if not python.is_file():
            run([sys.executable, "-m", "venv", str(env)])
    uv = shutil.which("uv")
    pip = (
        [uv, "pip", "install", "--python", str(python)]
        if uv
        else [str(python), "-m", "pip", "install"]
    )
    run(
        pip
        + [
            "--index-url",
            "https://download.pytorch.org/whl/cpu",
            "torch==2.10.0",
            "torchvision==0.25.0",
        ]
    )
    run(pip + ["-r", "requirements-presentation.txt"])
    run(
        [
            str(python),
            "-m",
            "services.presentation_worker",
            "--prepare-model",
            "--model-dir",
            str(ROOT / "models" / "xrv"),
        ]
    )
    # Build in a dedicated ignored directory so an existing development server's
    # node_modules and distributed frontend assets remain intact.
    source = ROOT / "frontend"
    build = ROOT / ".tools" / "presentation-build"
    shutil.copytree(
        source,
        build,
        dirs_exist_ok=True,
        ignore=shutil.ignore_patterns("node_modules", "dist", "dist-recorded", "e2e"),
    )
    run([npm, "--prefix", str(build), "ci"])
    run([npm, "--prefix", str(build), "run", "build"])
    shutil.copytree(
        build / "dist", ROOT / ".tools" / "presentation-ui", dirs_exist_ok=True
    )
    marker = ROOT / ".tools" / "presentation-python.txt"
    marker.parent.mkdir(exist_ok=True)
    marker.write_text(str(python) + "\n", encoding="utf-8")
    print(
        "Setup complete. Double-click Start-Hidden.bat to launch the local dashboard."
    )


if __name__ == "__main__":
    try:
        main()
    except (subprocess.CalledProcessError, OSError) as exc:
        raise SystemExit(
            f"Presentation setup failed: {exc}. Review the preceding command output."
        ) from None
