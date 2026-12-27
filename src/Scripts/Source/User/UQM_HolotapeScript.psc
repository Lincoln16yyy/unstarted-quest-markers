Scriptname UQM_HolotapeScript extends HAL7032:HAL7032

UQM_QuestTrackerScript Property Tracker Auto Const
Bool menuShuttingDown = false


Event OnHAL7032Ready()
    menuShuttingDown = false
    Debug.Trace("[UQM] HAL7032 holotape ready.")
    Dispatch("ShowMenu", None, None, None, None, None, None)
EndEvent


Event OnHAL7032Shutdown()
    menuShuttingDown = true
EndEvent


Function ShowMenu()
    Debug.Trace("[UQM] ShowMenu entered.")
    if menuShuttingDown
        return
    endif
    if Tracker == None
        ClearHome()
        PrintLine("UQM ERROR: controlador nao encontrado.")
        PrintLine("Pressione qualquer tecla para fechar.")
        ReadKey()
        End()
        return
    endif

    int selectedIndex = 0
    bool confirmed = false
    while !confirmed && !menuShuttingDown
        int optionStartRow = DrawMenu(selectedIndex)
        bool previousLocalEcho = LocalEcho
        bool previousCursorEnabled = CursorEnabled
        SetMenuSelectionRange(optionStartRow, 6, selectedIndex)
        LocalEcho = false
        CursorEnabled = false
        ReadCodeResult inputKey = ReadCode()
        int cursorIndex = CursorPositionRow - optionStartRow
        if !menuShuttingDown
            SetMenuSelectionRange(0, 0, 0)
        endif
        LocalEcho = previousLocalEcho
        CursorEnabled = previousCursorEnabled
        if menuShuttingDown
            return
        endif
        if !inputKey.IsValid
            menuShuttingDown = true
            End()
            return
        endif

        if cursorIndex >= 0 && cursorIndex <= 5
            selectedIndex = cursorIndex
            if inputKey.KeyCode == 13
                confirmed = true
            endif
        endif
    endwhile

    if menuShuttingDown
        return
    endif

    if selectedIndex == 0
        Tracker.RevealNext()
    elseif selectedIndex == 1
        Tracker.RevealFive()
    elseif selectedIndex == 2
        Tracker.ForceRefresh()
    elseif selectedIndex == 3
        Tracker.DiagnoseAvailability()
    elseif selectedIndex == 4
        Tracker.HideAll()
    else
        menuShuttingDown = true
        End()
        return
    endif

    if !menuShuttingDown
        Dispatch("ShowMenu", None, None, None, None, None, None)
    endif
EndFunction


Function SetMenuSelectionRange(Int startRow, Int optionCount, Int selectedIndex)
    if startRow <= 0 || optionCount <= 0
        CursorMove(0, 0)
        return
    endif
    CursorMove(startRow, -optionCount)
    CursorMove(startRow + selectedIndex, 1)
EndFunction


Int Function DrawMenu(Int selectedIndex)
    SetMenuSelectionRange(0, 0, 0)
    ClearHome()
    PrintLine("UNSTARTED QUEST MARKERS")
    PrintLine("")
    int optionStartRow = CursorPositionRow
    PrintLine("  Mostrar o proximo ponto")
    PrintLine("  Mostrar ate cinco pontos")
    PrintLine("  Atualizar pontos ativos")
    PrintLine("  Diagnosticar disponibilidade")
    PrintLine("  Ocultar todos os pontos")
    PrintLine("  Fechar")
    PrintLine("")
    PrintLine("Use cima/baixo para mover a faixa.")
    PrintLine("Enter seleciona; Tab fecha a fita.")
    CursorMove(optionStartRow + selectedIndex, 1)
    return optionStartRow
EndFunction
