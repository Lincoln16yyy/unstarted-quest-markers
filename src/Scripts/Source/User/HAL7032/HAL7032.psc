Scriptname HAL7032:HAL7032 extends ObjectReference

Struct ReadCodeResult
    Bool IsValid
    Int KeyCode
    Int CharCode
    String Character
EndStruct

Event OnHAL7032Ready()
EndEvent

Event OnHAL7032Shutdown()
EndEvent

Bool Property LocalEcho Auto
Bool Property CursorEnabled Auto
Int Property CursorPositionRow Auto

Function ClearHome()
EndFunction

Function CursorMove(Int row, Int column)
EndFunction

Function SetMenuSelectionRange(Int startRow, Int optionCount, Int selectedIndex)
EndFunction

Function PrintLine(String lineText = "")
EndFunction

Function Print(String text)
EndFunction

String Function ReadKey()
    return ""
EndFunction

String Function ReadLine(Int maxLength, String defaultValue)
    return ""
EndFunction

ReadCodeResult Function ReadCode()
    return new ReadCodeResult
EndFunction

Function Dispatch(String functionName, Var arg1 = None, Var arg2 = None, Var arg3 = None, Var arg4 = None, Var arg5 = None, Var arg6 = None)
EndFunction

Function End()
EndFunction
