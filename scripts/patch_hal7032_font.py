#!/usr/bin/env python3
"""Create a UQM-only HAL7032 copy that uses a complete device font."""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


FONT_ORIGINAL = 'private const cfgConsoleFontName:String = "Share-TechMono";'
FONT_PATCHED = 'private const cfgConsoleFontName:String = "Consolas";'


def run_ffdec(ffdec: Path, *args: str) -> None:
    result = subprocess.run(
        [str(ffdec), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.stdout:
        print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, end="", file=sys.stderr)
    if result.returncode:
        raise RuntimeError(f"FFDec failed with exit code {result.returncode}.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="original HAL7032.swf")
    parser.add_argument("--output", required=True, type=Path, help="UQM-only patched SWF output")
    default_ffdec = Path(
        os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
    ) / "FFDec" / "ffdec-cli.exe"
    parser.add_argument("--ffdec-cli", type=Path, default=default_ffdec)
    args = parser.parse_args()

    input_path = args.input.expanduser().resolve()
    output_path = args.output.expanduser().resolve()
    ffdec_path = args.ffdec_cli.expanduser().resolve()
    if not input_path.is_file():
        parser.error(f"Input SWF not found: {input_path}")
    if not ffdec_path.is_file():
        parser.error(f"FFDec CLI not found: {ffdec_path}")
    if input_path == output_path:
        parser.error("Input and output must be different files; keep the original unchanged.")

    with tempfile.TemporaryDirectory(prefix="uqm-hal-font-") as temp_name:
        temp = Path(temp_name)
        exported = temp / "exported"
        exported.mkdir()
        run_ffdec(ffdec_path, "-export", "script", str(exported), str(input_path))

        script_path = exported / "scripts" / "HAL7032.as"
        if not script_path.is_file():
            raise FileNotFoundError(f"HAL7032 ActionScript was not exported: {script_path}")
        source = script_path.read_text(encoding="utf-8")
        if source.count(FONT_ORIGINAL) != 1:
            raise ValueError("Expected the original Share-TechMono font declaration exactly once.")
        script_path.write_text(
            source.replace(FONT_ORIGINAL, FONT_PATCHED, 1),
            encoding="utf-8",
            newline="\n",
        )

        candidate = temp / "UQM_HAL7032.swf"
        run_ffdec(
            ffdec_path,
            "-importScript",
            str(input_path),
            str(candidate),
            str(exported / "scripts"),
        )

        verify = temp / "verify"
        verify.mkdir()
        run_ffdec(ffdec_path, "-export", "script", str(verify), str(candidate))
        patched_script = verify / "scripts" / "HAL7032.as"
        if not patched_script.is_file():
            raise RuntimeError("The generated SWF is missing HAL7032 ActionScript.")
        patched_source = patched_script.read_text(encoding="utf-8")
        if FONT_PATCHED not in patched_source or FONT_ORIGINAL in patched_source:
            raise RuntimeError("The generated SWF is missing the Consolas font fallback.")

        output_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(candidate, output_path)

    print(f"Created UQM-only HAL7032.swf: {output_path}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"patch_hal7032_font: {exc}", file=sys.stderr)
        raise SystemExit(1)
