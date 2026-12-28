#!/usr/bin/env python3
"""Build a UQM-only HAL terminal with a readable font and native selection."""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


FONT_ORIGINAL = 'private const cfgConsoleFontName:String = "Share-TechMono";'
FONT_PATCHED = 'private const cfgConsoleFontName:String = "Consolas";'
PATCH_SENTINEL = "BeginUQMMenuSelection"

PATCH_VARIABLES = """      // UQM native terminal selection
      private const UQM_MENU_FIRST_ROW:int = 3;
      private const UQM_MENU_OPTION_COUNT:int = 6;
      private var iMenuOptionStartRow:int = -1;
      private var iMenuOptionCount:int = 0;
      private var iMenuOptionIndex:int = 0;
      private var bUQMMenuStateSaved:Boolean = false;
      private var bUQMSavedCursorEnabled:Boolean = false;
      private var bUQMSavedMousePointerEnabled:Boolean = false;
"""

PATCH_HELPERS = """      private function BeginUQMMenuSelection() : void
      {
         if(!this.bUQMMenuStateSaved)
         {
            this.bUQMSavedCursorEnabled = this.CursorEnabled;
            this.bUQMSavedMousePointerEnabled = this.bMousePointerEnable;
            this.bUQMMenuStateSaved = true;
         }
         this.iMenuOptionStartRow = this.UQM_MENU_FIRST_ROW;
         this.iMenuOptionCount = this.UQM_MENU_OPTION_COUNT;
         var _loc1_:int = this.iCursorPositionLine;
         if(_loc1_ < this.iMenuOptionStartRow || _loc1_ >= this.iMenuOptionStartRow + this.iMenuOptionCount)
         {
            _loc1_ = this.iMenuOptionStartRow;
         }
         this.iMenuOptionIndex = _loc1_ - this.iMenuOptionStartRow;
         this.bMousePointerEnable = true;
         this.CursorEnabled = true;
         this.CursorMove(_loc1_,1);
         Mouse.show();
      }

      private function ClearUQMMenuSelection() : void
      {
         this.iMenuOptionStartRow = -1;
         this.iMenuOptionCount = 0;
         this.iMenuOptionIndex = 0;
         if(this.bUQMMenuStateSaved)
         {
            this.CursorEnabled = this.bUQMSavedCursorEnabled;
            this.bMousePointerEnable = this.bUQMSavedMousePointerEnabled;
            if(this.bMousePointerEnable)
            {
               Mouse.show();
            }
            else
            {
               Mouse.hide();
            }
            this.bUQMMenuStateSaved = false;
         }
      }

      private function GetUQMMenuRowFromMouse() : int
      {
         if(this.aScreenMemory == null || this.cfgTerminalColumns < 1 || this.iMenuOptionCount < 1)
         {
            return -1;
         }
         var _loc1_:int = this.GetCharIndexFromLineAndColumn(this.iMenuOptionStartRow,1);
         var _loc2_:int = this.GetCharIndexFromLineAndColumn(this.iMenuOptionStartRow + this.iMenuOptionCount - 1,this.cfgTerminalColumns);
         var _loc3_:TextField = this.aScreenMemory[_loc1_] as TextField;
         var _loc4_:TextField = this.aScreenMemory[_loc2_] as TextField;
         if(_loc3_ == null || _loc4_ == null || this.mouseX < _loc3_.x || this.mouseX >= _loc4_.x + _loc4_.width)
         {
            return -1;
         }
         var _loc5_:int = this.iMenuOptionStartRow;
         while(_loc5_ < this.iMenuOptionStartRow + this.iMenuOptionCount)
         {
            var _loc6_:TextField = this.aScreenMemory[this.GetCharIndexFromLineAndColumn(_loc5_,1)] as TextField;
            if(_loc6_ == null)
            {
               return -1;
            }
            var _loc7_:Number = _loc6_.y + _loc6_.height;
            if(_loc5_ + 1 < this.iMenuOptionStartRow + this.iMenuOptionCount)
            {
               var _loc8_:TextField = this.aScreenMemory[this.GetCharIndexFromLineAndColumn(_loc5_ + 1,1)] as TextField;
               if(_loc8_ != null)
               {
                  _loc7_ = _loc8_.y;
               }
            }
            else if(_loc5_ > this.iMenuOptionStartRow)
            {
               var _loc9_:TextField = this.aScreenMemory[this.GetCharIndexFromLineAndColumn(_loc5_ - 1,1)] as TextField;
               if(_loc9_ != null)
               {
                  _loc7_ = _loc6_.y + (_loc6_.y - _loc9_.y);
               }
            }
            if(this.mouseY >= _loc6_.y && this.mouseY < _loc7_)
            {
               return _loc5_;
            }
            _loc5_++;
         }
         return -1;
      }

      private function SelectUQMMenuRow(param1:int) : void
      {
         if(param1 < this.iMenuOptionStartRow || param1 >= this.iMenuOptionStartRow + this.iMenuOptionCount)
         {
            return;
         }
         this.iMenuOptionIndex = param1 - this.iMenuOptionStartRow;
         this.CursorMove(param1,1);
      }

      private function MoveUQMMenuSelection(param1:int) : void
      {
         if(this.iMenuOptionCount < 1)
         {
            return;
         }
         var _loc1_:int = this.iMenuOptionIndex + param1;
         if(_loc1_ < 0)
         {
            _loc1_ = this.iMenuOptionCount - 1;
         }
         if(_loc1_ >= this.iMenuOptionCount)
         {
            _loc1_ = 0;
         }
         this.SelectUQMMenuRow(this.iMenuOptionStartRow + _loc1_);
         if(this.BGSCodeObj)
         {
            BGSExternalInterface.call(this.BGSCodeObj,"playSound","UITerminalCharEnter");
         }
      }

      private function CompleteUQMMenuSelection() : void
      {
         if(this.iReadAsyncMode != this.READASYNCMODE_CODE || this.iMenuOptionCount < 1)
         {
            return;
         }
         var _loc1_:int = 49 + this.iMenuOptionIndex;
         this.sReadAsyncBuffer = _loc1_ + ":" + _loc1_ + ":" + String.fromCharCode(_loc1_);
         this.ClearUQMMenuSelection();
         this.iReadAsyncMode = this.READASYNCMODE_NONE;
         this.iReadStartIndex = -1;
         this.iReadMaxLength = 0;
         if(this.BGSCodeObj)
         {
            BGSExternalInterface.call(this.BGSCodeObj,"playSound","UITerminalCharEnter");
         }
         if(F4SE)
         {
            F4SE.SendExternalEvent(this.ReadAsyncResultEvent,this.sReadAsyncBuffer);
         }
         else
         {
            trace("PapyrusTerminal: ERROR - Failed to send terminal selection to Papyrus; F4SE API object is unavailable.");
         }
      }

      private function procUQMMouseMove(param1:MouseEvent) : void
      {
         if(this.iReadAsyncMode == this.READASYNCMODE_CODE && this.iMenuOptionCount > 0)
         {
            this.SelectUQMMenuRow(this.GetUQMMenuRowFromMouse());
         }
      }

      private function procUQMMouseClick(param1:MouseEvent) : void
      {
         if(this.iReadAsyncMode == this.READASYNCMODE_CODE && this.iMenuOptionCount > 0)
         {
            var _loc1_:int = this.GetUQMMenuRowFromMouse();
            if(_loc1_ >= this.iMenuOptionStartRow && _loc1_ < this.iMenuOptionStartRow + this.iMenuOptionCount)
            {
               this.SelectUQMMenuRow(_loc1_);
               this.CompleteUQMMenuSelection();
            }
         }
      }

"""


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise ValueError(f"Expected one {label} anchor in HAL7032.as; found {count}.")
    return source.replace(old, new, 1)


def patch_source(source: str) -> str:
    if PATCH_SENTINEL in source or "procUQMMouseMove" in source:
        raise ValueError("The HAL7032 input already contains the UQM selection patch.")

    source = replace_once(
        source,
        "   import flash.events.Event;\n",
        "   import flash.events.Event;\n   import flash.events.MouseEvent;\n",
        "mouse event import",
    )
    source = replace_once(
        source,
        "      private var bCursorEnabled:Boolean = true;\n",
        "      private var bCursorEnabled:Boolean = true;\n\n" + PATCH_VARIABLES,
        "selection fields",
    )
    source = replace_once(
        source,
        "         this.cKeyboardInput.addEventListener(InputEvent.TEXT_INPUT,this.procTextInput);\n",
        "         this.cKeyboardInput.addEventListener(InputEvent.TEXT_INPUT,this.procTextInput);\n"
        "         this.addEventListener(MouseEvent.MOUSE_MOVE,this.procUQMMouseMove);\n"
        "         this.addEventListener(MouseEvent.CLICK,this.procUQMMouseClick);\n",
        "mouse event registration",
    )
    source = replace_once(
        source,
        "         removeEventListener(InputEvent.TEXT_INPUT,this.procTextInput);\n",
        "         removeEventListener(InputEvent.TEXT_INPUT,this.procTextInput);\n"
        "         removeEventListener(MouseEvent.MOUSE_MOVE,this.procUQMMouseMove);\n"
        "         removeEventListener(MouseEvent.CLICK,this.procUQMMouseClick);\n"
        "         this.ClearUQMMenuSelection();\n",
        "mouse event cleanup",
    )
    source = replace_once(
        source,
        "      public function set CursorEnabled(param1:Boolean) : *\n",
        PATCH_HELPERS + "      public function set CursorEnabled(param1:Boolean) : *\n",
        "selection helpers",
    )

    read_code_pattern = re.compile(
        r"(      public function ReadCodeAsyncBegin\(\) : Boolean\n"
        r"      \{\n.*?this\.iReadAsyncMode = this\.READASYNCMODE_CODE;\n)"
        r"(            return true;)",
        re.DOTALL,
    )
    source, replacements = read_code_pattern.subn(
        r"\1            this.BeginUQMMenuSelection();\n\2",
        source,
        count=1,
    )
    if replacements != 1:
        raise ValueError(f"Expected one ReadCodeAsyncBegin anchor in HAL7032.as; found {replacements}.")

    source = replace_once(
        source,
        "      public function ReadAsyncCancel() : *\n      {\n",
        "      public function ReadAsyncCancel() : *\n      {\n"
        "         this.ClearUQMMenuSelection();\n",
        "selection cancel cleanup",
    )
    source = replace_once(
        source,
        "            case Keyboard.ENTER:\n"
        "               if(this.iReadAsyncMode == this.READASYNCMODE_LINE)\n",
        "            case Keyboard.ENTER:\n"
        "               if(this.iReadAsyncMode == this.READASYNCMODE_CODE && this.iMenuOptionCount > 0)\n"
        "               {\n"
        "                  this.CompleteUQMMenuSelection();\n"
        "                  break;\n"
        "               }\n"
        "               if(this.iReadAsyncMode == this.READASYNCMODE_LINE)\n",
        "native Enter handler",
    )
    read_code_input_pattern = re.compile(
        r"         else if\(this\.iReadAsyncMode == this\.READASYNCMODE_CODE\)\n"
        r"         \{\n.*?\n"
        r"         \}\n(?=         else if\(this\.bScreenEchoEnable\))",
        re.DOTALL,
    )
    read_code_input = """         else if(this.iReadAsyncMode == this.READASYNCMODE_CODE)
         {
            if(this.iMenuOptionCount > 0)
            {
               if(param1.keyCode == Keyboard.UP || param1.keyCode == Keyboard.LEFT)
               {
                  this.MoveUQMMenuSelection(-1);
                  return;
               }
               if(param1.keyCode == Keyboard.DOWN || param1.keyCode == Keyboard.RIGHT)
               {
                  this.MoveUQMMenuSelection(1);
                  return;
               }
               if(param1.keyCode >= 49 && param1.keyCode <= 54)
               {
                  this.iMenuOptionIndex = param1.keyCode - 49;
                  this.CompleteUQMMenuSelection();
                  return;
               }
               if(param1.keyCode == Keyboard.ENTER)
               {
                  this.CompleteUQMMenuSelection();
                  return;
               }
            }
            this.iReadAsyncMode = this.READASYNCMODE_NONE;
            if(F4SE)
            {
               this.sReadAsyncBuffer = param1.keyCode + ":" + param1.charCode + ":" + String.fromCharCode(param1.charCode);
               this.ClearUQMMenuSelection();
               trace("PapyrusTerminal: DEBUG - [ReadCode] Sending OnReadAsyncResult(" + this.sReadAsyncBuffer + ")...");
               F4SE.SendExternalEvent(this.ReadAsyncResultEvent,this.sReadAsyncBuffer);
            }
            else
            {
               trace("PapyrusTerminal: ERROR - [ReadCode] Failed to send OnReadAsyncResult notification; F4SE API object is unavailable.");
            }
         }
"""
    source, replacements = read_code_input_pattern.subn(read_code_input, source, count=1)
    if replacements != 1:
        raise ValueError(f"Expected one ReadCode input handler in HAL7032.as; found {replacements}.")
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
        source = source.replace(FONT_ORIGINAL, FONT_PATCHED, 1)
        script_path.write_text(patch_source(source), encoding="utf-8", newline="\n")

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
        required_markers = (
            FONT_PATCHED,
            PATCH_SENTINEL,
            "this.CursorEnabled = true;",
            "this.BeginUQMMenuSelection();",
            "this.addEventListener(MouseEvent.MOUSE_MOVE,this.procUQMMouseMove);",
            "this.addEventListener(MouseEvent.CLICK,this.procUQMMouseClick);",
            "this.mouseX < _loc3_.x",
            "this.mouseY >= _loc6_.y",
            "this.MoveUQMMenuSelection(-1);",
            "param1.keyCode == Keyboard.LEFT",
            "param1.keyCode == Keyboard.RIGHT",
            'this.sReadAsyncBuffer = _loc1_ + ":" + _loc1_ + ":" + String.fromCharCode(_loc1_);',
            "CompleteUQMMenuSelection",
        )
        if FONT_ORIGINAL in patched_source or any(marker not in patched_source for marker in required_markers):
            raise RuntimeError("The generated SWF is missing the UQM font or native selection support.")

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
