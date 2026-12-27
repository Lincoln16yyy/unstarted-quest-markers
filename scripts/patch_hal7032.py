#!/usr/bin/env python3
"""Patch a user-supplied HAL7032.swf to display a terminal-style menu highlight."""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


PATCH_SENTINEL = "SetUQMMenuSelection"

PATCH_VARIABLES = """      // UQM menu highlight support
      private var iMenuOptionStartRow:int = -1;
      private var iMenuOptionCount:int = 0;
      private var iMenuOptionIndex:int = 0;
      private var iMenuHighlightedRow:int = -1;
      private var aMenuOriginalStyles:Array = [];
"""

PATCH_CURSOR_MOVE = """      public function CursorMovePapyrus(param1:Object, ... rest) : void
      {
         var _loc3_:int = 0;
         var _loc4_:int = 0;
         if(param1 != null && rest != null && rest[0] != null)
         {
            _loc3_ = int(param1);
            _loc4_ = int(rest[0]);
            trace("Cursor moving to:" + _loc3_ + ", " + _loc4_);
            if(_loc3_ == 0 && _loc4_ == 0)
            {
               this.ClearUQMMenuSelection();
               return;
            }
            if(_loc4_ < 0)
            {
               this.SetUQMMenuSelection(_loc3_,-_loc4_);
               return;
            }
            if(this.iMenuOptionCount > 0 && _loc3_ >= this.iMenuOptionStartRow && _loc3_ < this.iMenuOptionStartRow + this.iMenuOptionCount)
            {
               this.iMenuOptionIndex = _loc3_ - this.iMenuOptionStartRow;
               this.ApplyMenuSelectionHighlight(_loc3_);
            }
            this.CursorMove(_loc3_,_loc4_);
         }
      }

"""

PATCH_HELPERS = """      private function SetUQMMenuSelection(param1:int, param2:int) : void
      {
         this.ClearMenuSelectionHighlight();
         this.iMenuOptionStartRow = -1;
         this.iMenuOptionCount = 0;
         this.iMenuOptionIndex = 0;
         if(param1 < 1 || param2 < 1 || param1 + param2 - 1 > this.cfgTerminalLines)
         {
            return;
         }
         this.iMenuOptionStartRow = param1;
         this.iMenuOptionCount = param2;
         this.ApplyMenuSelectionHighlight(this.iMenuOptionStartRow);
         this.CursorMove(this.iMenuOptionStartRow,1);
      }

      private function ClearUQMMenuSelection() : void
      {
         this.ClearMenuSelectionHighlight();
         this.iMenuOptionStartRow = -1;
         this.iMenuOptionCount = 0;
         this.iMenuOptionIndex = 0;
      }

      private function MoveMenuSelection(param1:int) : void
      {
         if(this.iMenuOptionCount < 1)
         {
            return;
         }
         this.iMenuOptionIndex += param1;
         if(this.iMenuOptionIndex < 0)
         {
            this.iMenuOptionIndex = this.iMenuOptionCount - 1;
         }
         if(this.iMenuOptionIndex >= this.iMenuOptionCount)
         {
            this.iMenuOptionIndex = 0;
         }
         this.ApplyMenuSelectionHighlight(this.iMenuOptionStartRow + this.iMenuOptionIndex);
         this.CursorMove(this.iMenuOptionStartRow + this.iMenuOptionIndex,1);
      }

      private function ApplyMenuSelectionHighlight(param1:int) : void
      {
         if(this.iMenuHighlightedRow == param1 || this.aScreenMemory == null)
         {
            return;
         }
         this.ClearMenuSelectionHighlight();
         var _loc2_:int = this.GetCharIndexFromLineAndColumn(param1,1);
         var _loc3_:int = 0;
         while(_loc3_ < this.cfgTerminalColumns)
         {
            var _loc4_:TextField = this.aScreenMemory[_loc2_ + _loc3_] as TextField;
            if(_loc4_ != null)
            {
               this.aMenuOriginalStyles.push({
                  field:_loc4_,
                  format:_loc4_.getTextFormat(),
                  background:_loc4_.background,
                  backgroundColor:_loc4_.backgroundColor
               });
               var _loc5_:TextFormat = _loc4_.getTextFormat();
               _loc5_.color = this.COLOR_BLACK;
               _loc4_.setTextFormat(_loc5_);
               _loc4_.backgroundColor = this.COLOR_WHITE;
               _loc4_.background = true;
            }
            _loc3_++;
         }
         this.iMenuHighlightedRow = param1;
      }

      private function ClearMenuSelectionHighlight() : void
      {
         var _loc1_:int = 0;
         while(_loc1_ < this.aMenuOriginalStyles.length)
         {
            var _loc2_:Object = this.aMenuOriginalStyles[_loc1_];
            var _loc3_:TextField = _loc2_.field as TextField;
            if(_loc3_ != null)
            {
               _loc3_.setTextFormat(_loc2_.format as TextFormat);
               _loc3_.background = Boolean(_loc2_.background);
               _loc3_.backgroundColor = uint(_loc2_.backgroundColor);
            }
            _loc1_++;
         }
         this.aMenuOriginalStyles = [];
         this.iMenuHighlightedRow = -1;
      }

"""


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise ValueError(f"Expected one {label} anchor in HAL7032.as; found {count}.")
    return source.replace(old, new, 1)


def patch_source(source: str) -> str:
    if PATCH_SENTINEL in source or "SetMenuSelectionRangePapyrus" in source:
        raise ValueError("This HAL7032.swf already contains the UQM selection patch.")

    source = replace_once(
        source,
        "      private var bCursorEnabled:Boolean = true;\n",
        "      private var bCursorEnabled:Boolean = true;\n\n" + PATCH_VARIABLES,
        "selection fields",
    )
    cursor_pattern = re.compile(
        r"      public function CursorMovePapyrus\(param1:Object, \.\.\. rest\) : void\n"
        r".*?\n"
        r"      public function ReadLineAsyncBeginPapyrus\(param1:Object, \.\.\. rest\) : Boolean\n",
        re.DOTALL,
    )
    source, replacements = cursor_pattern.subn(
        PATCH_CURSOR_MOVE
        + "      public function ReadLineAsyncBeginPapyrus(param1:Object, ... rest) : Boolean\n",
        source,
        count=1,
    )
    if replacements != 1:
        raise ValueError(f"Expected one cursor API wrapper anchor in HAL7032.as; found {replacements}.")
    source = replace_once(
        source,
        "      public function set CursorEnabled(param1:Boolean) : *\n",
        PATCH_HELPERS + "      public function set CursorEnabled(param1:Boolean) : *\n",
        "selection helpers",
    )
    source = replace_once(
        source,
        "            case Keyboard.UP:\n               if(this.bScreenEchoEnable)\n",
        "            case Keyboard.UP:\n"
        "               if(this.iReadAsyncMode == this.READASYNCMODE_CODE && this.iMenuOptionCount > 0)\n"
        "               {\n"
        "                  this.MoveMenuSelection(-1);\n"
        "                  break;\n"
        "               }\n"
        "               if(this.bScreenEchoEnable)\n",
        "up-arrow handler",
    )
    source = replace_once(
        source,
        "            case Keyboard.DOWN:\n               if(this.bScreenEchoEnable)\n",
        "            case Keyboard.DOWN:\n"
        "               if(this.iReadAsyncMode == this.READASYNCMODE_CODE && this.iMenuOptionCount > 0)\n"
        "               {\n"
        "                  this.MoveMenuSelection(1);\n"
        "                  break;\n"
        "               }\n"
        "               if(this.bScreenEchoEnable)\n",
        "down-arrow handler",
    )
    return source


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
    parser.add_argument("--input", required=True, type=Path, help="HAL7032.swf without the UQM menu patch")
    parser.add_argument("--output", required=True, type=Path, help="patched SWF output path")
    default_ffdec = Path(
        os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
    ) / "FFDec" / "ffdec-cli.exe"
    parser.add_argument("--ffdec-cli", type=Path, default=default_ffdec)
    args = parser.parse_args()

    source_path = args.input.expanduser().resolve()
    output_path = args.output.expanduser().resolve()
    ffdec_path = args.ffdec_cli.expanduser().resolve()
    if not source_path.is_file():
        parser.error(f"Input SWF not found: {source_path}")
    if not ffdec_path.is_file():
        parser.error(f"FFDec CLI not found: {ffdec_path}")
    if source_path == output_path:
        parser.error("Input and output must be different files; keep the original as a backup.")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="uqm-hal7032-") as temp_name:
        temp = Path(temp_name)
        exported = temp / "exported"
        exported.mkdir()
        run_ffdec(ffdec_path, "-export", "script", str(exported), str(source_path))

        script_path = exported / "scripts" / "HAL7032.as"
        if not script_path.is_file():
            raise FileNotFoundError(f"HAL7032 ActionScript was not exported: {script_path}")
        source = script_path.read_text(encoding="utf-8")
        script_path.write_text(patch_source(source), encoding="utf-8", newline="\n")

        candidate = temp / "patched.swf"
        run_ffdec(
            ffdec_path,
            "-importScript",
            str(source_path),
            str(candidate),
            str(exported / "scripts"),
        )

        verify = temp / "verify"
        verify.mkdir()
        run_ffdec(ffdec_path, "-export", "script", str(verify), str(candidate))
        patched_script = verify / "scripts" / "HAL7032.as"
        if not patched_script.is_file() or PATCH_SENTINEL not in patched_script.read_text(encoding="utf-8"):
            raise RuntimeError("The generated SWF is missing the UQM selection patch.")
        shutil.copy2(candidate, output_path)

    print(f"Patched HAL7032.swf: {output_path}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"patch_hal7032: {exc}", file=sys.stderr)
        raise SystemExit(1)
