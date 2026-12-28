Scriptname UQM_HolotapeTerminalScript extends Terminal Hidden Const

UQM_QuestTrackerScript Property Tracker Auto Const

Function Fragment_Terminal_01(ObjectReference akTerminalRef)
    DispatchAction(1)
EndFunction

Function Fragment_Terminal_02(ObjectReference akTerminalRef)
    DispatchAction(2)
EndFunction

Function Fragment_Terminal_03(ObjectReference akTerminalRef)
    DispatchAction(3)
EndFunction

Function Fragment_Terminal_04(ObjectReference akTerminalRef)
    DispatchAction(4)
EndFunction

Function Fragment_Terminal_05(ObjectReference akTerminalRef)
    DispatchAction(5)
EndFunction

Function DispatchAction(Int actionIndex)
    if Tracker == None
        Debug.Trace("[UQM] Terminal action failed: quest tracker is missing.")
        Debug.Notification("UQM: controlador da missao nao encontrado.")
        return
    endif

    if actionIndex == 1
        Tracker.RevealNext()
    elseif actionIndex == 2
        Tracker.RevealFive()
    elseif actionIndex == 3
        Tracker.ForceRefresh()
    elseif actionIndex == 4
        Tracker.DiagnoseAvailability()
    elseif actionIndex == 5
        Tracker.HideAll()
    endif
EndFunction
