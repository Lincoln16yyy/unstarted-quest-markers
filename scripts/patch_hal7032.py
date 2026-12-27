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


PATCH_SENTINEL = "procMouseClick"

PATCH_VARIABLES = """      // UQM menu highlight support
      private const UQM_MENU_TITLE:String = "UNSTARTED QUEST MARKERS";
      private const UQM_MENU_FIRST_ROW:int = 3;
      private const UQM_MENU_OPTION_COUNT:int = 6;
      private var iMenuOptionStartRow:int = -1;
      private var iMenuOptionCount:int = 0;
      private var iMenuOptionIndex:int = 0;
      private var iMenuHighlightedRow:int = -1;
      private var aMenuOriginalStyles:Array = [];
      private var cUQMMenuHighlight:Shape;
      private var bUQMMenuStateSaved:Boolean = false;
      private var bUQMSavedScreenEcho:Boolean = true;
      private var bUQMSavedCursorEnabled:Boolean = true;
      private var bUQMSavedMousePointerEnabled:Boolean = false;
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

      private function IsUQMMenuScreen() : Boolean
      {
         if(this.aScreenMemory == null || this.aScreenMemory.length < 23)
         {
            return false;
         }
         var _loc1_:String = "";
         var _loc2_:int = 0;
         while(_loc2_ < 23)
         {
            var _loc3_:TextField = this.aScreenMemory[_loc2_] as TextField;
            if(_loc3_ == null)
            {
               return false;
            }
            _loc1_ += _loc3_.text;
            _loc2_++;
         }
         return _loc1_ == this.UQM_MENU_TITLE;
      }

      private function ClearUQMMenuSelection() : void
      {
         this.ClearMenuSelectionHighlight();
         this.iMenuOptionStartRow = -1;
         this.iMenuOptionCount = 0;
         this.iMenuOptionIndex = 0;
         if(this.bUQMMenuStateSaved)
         {
            this.bScreenEchoEnable = this.bUQMSavedScreenEcho;
            this.bCursorEnabled = this.bUQMSavedCursorEnabled;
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

      private function BeginUQMMenuSelection() : void
      {
         if(!this.IsUQMMenuScreen())
         {
            return;
         }
         if(!this.bUQMMenuStateSaved)
         {
            this.bUQMSavedScreenEcho = this.bScreenEchoEnable;
            this.bUQMSavedCursorEnabled = this.bCursorEnabled;
            this.bUQMSavedMousePointerEnabled = this.bMousePointerEnable;
            this.bUQMMenuStateSaved = true;
         }
         this.bScreenEchoEnable = false;
         this.bCursorEnabled = false;
         this.bMousePointerEnable = true;
         var _loc1_:int = this.iCursorPositionLine;
         if(_loc1_ < this.UQM_MENU_FIRST_ROW || _loc1_ >= this.UQM_MENU_FIRST_ROW + this.UQM_MENU_OPTION_COUNT)
         {
            _loc1_ = this.UQM_MENU_FIRST_ROW;
         }
         this.SetUQMMenuSelection(this.UQM_MENU_FIRST_ROW,this.UQM_MENU_OPTION_COUNT);
         this.SelectMenuOption(_loc1_);
         Mouse.show();
      }

      private function MoveMenuSelection(param1:int) : void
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
         this.SelectMenuOption(this.iMenuOptionStartRow + _loc1_);
      }

      private function SelectMenuOption(param1:int) : void
      {
         if(this.iMenuOptionCount < 1 || param1 < this.iMenuOptionStartRow || param1 >= this.iMenuOptionStartRow + this.iMenuOptionCount)
         {
            return;
         }
         var _loc1_:int = param1 - this.iMenuOptionStartRow;
         if(_loc1_ == this.iMenuOptionIndex && this.iMenuHighlightedRow == param1)
         {
            return;
         }
         this.iMenuOptionIndex = _loc1_;
         this.ApplyMenuSelectionHighlight(param1);
         this.CursorMove(param1,1);
      }

      private function GetUQMMenuRowFromMouse() : int
      {
         if(this.cfgTerminalLines < 1 || this.cfgTerminalResolutionY <= 0)
         {
            return -1;
         }
         return int(Math.floor((this.mouseY - this.cfgDisplayTopMargin) / (this.cfgTerminalResolutionY / this.cfgTerminalLines))) + 1;
      }

      private function procMouseMove(param1:MouseEvent) : void
      {
         if(this.iReadAsyncMode == this.READASYNCMODE_CODE && this.iMenuOptionCount > 0)
         {
            this.SelectMenuOption(this.GetUQMMenuRowFromMouse());
         }
      }

      private function procMouseClick(param1:MouseEvent) : void
      {
         if(this.iReadAsyncMode == this.READASYNCMODE_CODE && this.iMenuOptionCount > 0)
         {
            var _loc1_:int = this.GetUQMMenuRowFromMouse();
            if(_loc1_ >= this.iMenuOptionStartRow && _loc1_ < this.iMenuOptionStartRow + this.iMenuOptionCount)
            {
               this.SelectMenuOption(_loc1_);
               this.CompleteUQMMenuSelection();
            }
         }
      }

      private function GetUQMMenuSelectionBuffer() : String
      {
         var _loc1_:int = 49 + this.iMenuOptionIndex;
         return Keyboard.ENTER + ":" + _loc1_ + ":" + String.fromCharCode(_loc1_);
      }

      private function CompleteUQMMenuSelection() : void
      {
         if(this.iReadAsyncMode != this.READASYNCMODE_CODE)
         {
            return;
         }
         this.sReadAsyncBuffer = this.GetUQMMenuSelectionBuffer();
         this.ClearUQMMenuSelection();
         this.iReadAsyncMode = this.READASYNCMODE_NONE;
         this.iReadStartIndex = -1;
         if(F4SE)
         {
            F4SE.SendExternalEvent(this.ReadAsyncResultEvent,this.sReadAsyncBuffer);
         }
         else
         {
            trace("PapyrusTerminal: ERROR - Failed to send menu click to Papyrus; F4SE API object is unavailable.");
         }
      }

      private function ApplyMenuSelectionHighlight(param1:int) : void
      {
         if(this.iMenuHighlightedRow == param1 || this.aScreenMemory == null)
         {
            return;
         }
         this.ClearMenuSelectionHighlight();
         var _loc2_:int = this.GetCharIndexFromLineAndColumn(param1,1);
         var _loc3_:TextField = this.aScreenMemory[_loc2_] as TextField;
         var _loc4_:TextField = this.aScreenMemory[_loc2_ + this.cfgTerminalColumns - 1] as TextField;
         if(_loc3_ == null || _loc4_ == null)
         {
            return;
         }
         if(this.cUQMMenuHighlight == null)
         {
            this.cUQMMenuHighlight = new Shape();
            this.addChildAt(this.cUQMMenuHighlight,this.getChildIndex(_loc3_));
         }
         this.cUQMMenuHighlight.graphics.clear();
         this.cUQMMenuHighlight.graphics.beginFill(this.COLOR_WHITE,1);
         this.cUQMMenuHighlight.graphics.drawRect(_loc3_.x,_loc3_.y,_loc4_.x + _loc4_.width - _loc3_.x,_loc3_.height);
         this.cUQMMenuHighlight.graphics.endFill();
         var _loc5_:int = 0;
         while(_loc5_ < this.cfgTerminalColumns)
         {
            var _loc6_:TextField = this.aScreenMemory[_loc2_ + _loc5_] as TextField;
            if(_loc6_ != null && _loc6_.text != "")
            {
               this.aMenuOriginalStyles.push({
                  field:_loc6_,
                  format:_loc6_.getTextFormat()
               });
               var _loc7_:TextFormat = _loc6_.getTextFormat();
               _loc7_.color = this.COLOR_BLACK;
               _loc6_.setTextFormat(_loc7_);
            }
            _loc5_++;
         }
         this.iMenuHighlightedRow = param1;
      }

      private function ClearMenuSelectionHighlight() : void
      {
         if(this.cUQMMenuHighlight != null)
         {
            this.cUQMMenuHighlight.graphics.clear();
         }
         var _loc1_:int = 0;
         while(_loc1_ < this.aMenuOriginalStyles.length)
         {
            var _loc2_:Object = this.aMenuOriginalStyles[_loc1_];
            var _loc3_:TextField = _loc2_.field as TextField;
            if(_loc3_ != null)
            {
               _loc3_.setTextFormat(_loc2_.format as TextFormat);
            }
            _loc1_++;
         }
         this.aMenuOriginalStyles = [];
         this.iMenuHighlightedRow = -1;
      }

"""

PATCH_READ_CODE_BEGIN = """      public function ReadCodeAsyncBegin() : Boolean
      {
         if(this.iReadAsyncMode == this.READASYNCMODE_NONE)
         {
            trace("PapyrusTerminal: DEBUG - ReadCodeAsyncBegin() called.");
            this.sReadAsyncBuffer = "";
            this.iReadStartIndex = -1;
            this.iReadMaxLength = 0;
            this.iReadAsyncMode = this.READASYNCMODE_CODE;
            this.BeginUQMMenuSelection();
            return true;
         }
         trace("PapyrusTerminal: ReadCodeAsyncBegin() failed. Read operation already in progress.");
         return false;
      }

"""

def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise ValueError(f"Expected one {label} anchor in HAL7032.as; found {count}.")
    return source.replace(old, new, 1)


def patch_source(source: str) -> str:
    if any(marker in source for marker in (PATCH_SENTINEL, "SetUQMMenuSelection", "SetMenuSelectionRangePapyrus")):
        raise ValueError("This HAL7032.swf already contains the UQM selection patch.")

    source = replace_once(
        source,
        "   import flash.events.Event;\n",
        "   import flash.events.Event;\n   import flash.events.MouseEvent;\n   import flash.display.Shape;\n",
        "MouseEvent import",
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
        "         this.addEventListener(MouseEvent.MOUSE_MOVE,this.procMouseMove);\n"
        "         this.addEventListener(MouseEvent.CLICK,this.procMouseClick);\n",
        "mouse event registration",
    )
    source = replace_once(
        source,
        "         removeEventListener(InputEvent.TEXT_INPUT,this.procTextInput);\n",
        "         removeEventListener(InputEvent.TEXT_INPUT,this.procTextInput);\n"
        "         removeEventListener(MouseEvent.MOUSE_MOVE,this.procMouseMove);\n"
        "         removeEventListener(MouseEvent.CLICK,this.procMouseClick);\n"
        "         this.ClearUQMMenuSelection();\n",
        "mouse event cleanup",
    )
    source = replace_once(
        source,
        "      public function set CursorEnabled(param1:Boolean) : *\n",
        PATCH_HELPERS + "      public function set CursorEnabled(param1:Boolean) : *\n",
        "selection helpers",
    )
    source = replace_once(
        source,
        "      public function ReadAsyncCancel() : *\n      {\n",
        "      public function ReadAsyncCancel() : *\n      {\n"
        "         this.ClearUQMMenuSelection();\n",
        "selection cancel cleanup",
    )
    read_code_pattern = re.compile(
        r"      public function ReadCodeAsyncBegin\(\) : Boolean\n"
        r".*?\n"
        r"      public function ReadAsyncCancel\(\) : \*\n",
        re.DOTALL,
    )
    source, replacements = read_code_pattern.subn(
        PATCH_READ_CODE_BEGIN + "      public function ReadAsyncCancel() : *\n",
        source,
        count=1,
    )
    if replacements != 1:
        raise ValueError(f"Expected one ReadCodeAsyncBegin anchor in HAL7032.as; found {replacements}.")
    enter_case_pattern = re.compile(
        r"(case Keyboard\.ENTER:\s*.*?if\(this\.iReadAsyncMode == this\.READASYNCMODE_CODE\)\s*\{\s*)",
        re.DOTALL,
    )
    source, replacements = enter_case_pattern.subn(
        lambda match: match.group(1)
        + "                  if(this.iMenuOptionCount > 0)\n"
        + "                  {\n"
        + "                     this.CompleteUQMMenuSelection();\n"
        + "                     break;\n"
        + "                  }\n",
        source,
        count=1,
    )
    if replacements != 1:
        raise ValueError(f"Expected one Enter key handler in HAL7032.as; found {replacements}.")
    source = replace_once(
        source,
        "               this.sReadAsyncBuffer = param1.keyCode + \":\" + param1.charCode + \":\" + String.fromCharCode(param1.charCode);\n"
        "               trace(\"PapyrusTerminal: DEBUG - [ReadCode] Sending OnReadAsyncResult(\" + this.sReadAsyncBuffer + \")...\");\n",
        "               this.sReadAsyncBuffer = param1.keyCode + \":\" + param1.charCode + \":\" + String.fromCharCode(param1.charCode);\n"
        "               if(this.iMenuOptionCount > 0 && param1.keyCode == Keyboard.ENTER)\n"
        "               {\n"
        "                  this.sReadAsyncBuffer = this.GetUQMMenuSelectionBuffer();\n"
        "               }\n"
        "               this.ClearUQMMenuSelection();\n"
        "               trace(\"PapyrusTerminal: DEBUG - [ReadCode] Sending OnReadAsyncResult(\" + this.sReadAsyncBuffer + \")...\");\n",
        "ReadCode result buffer",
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
        if not patched_script.is_file():
            raise RuntimeError("The generated SWF is missing the UQM selection patch.")
        patched_source = patched_script.read_text(encoding="utf-8")
        required_markers = (
            PATCH_SENTINEL,
            "IsUQMMenuScreen",
            "if(!this.IsUQMMenuScreen())",
        )
        if any(marker not in patched_source for marker in required_markers):
            raise RuntimeError("The generated SWF is missing the isolated UQM selection patch.")
        shutil.copy2(candidate, output_path)

    print(f"Patched HAL7032.swf: {output_path}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"patch_hal7032: {exc}", file=sys.stderr)
        raise SystemExit(1)
