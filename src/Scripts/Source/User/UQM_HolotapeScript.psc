Scriptname UQM_HolotapeScript extends HAL7032:HAL7032

UQM_QuestTrackerScript Property Tracker Auto Const
Bool menuShuttingDown = false


Event OnHAL7032Ready()
    menuShuttingDown = false
    Debug.Trace("[UQM] HAL7032 holotape ready.")
    Debug.Notification("UQM: fita aberta. Buscas e atualizacoes podem levar alguns segundos.")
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

    while !menuShuttingDown
        int selectedIndex = 0
        bool confirmed = false
        while !confirmed && !menuShuttingDown
            DrawMenu(selectedIndex)
            ReadCodeResult inputKey = ReadCode()
            int cursorIndex = selectedIndex
            if menuShuttingDown
                return
            endif
            if !inputKey.IsValid
                menuShuttingDown = true
                End()
                return
            endif

            bool selectionConfirmed = false
            if inputKey.KeyCode == 38
                cursorIndex -= 1
                if cursorIndex < 0
                    cursorIndex = 5
                endif
            elseif inputKey.KeyCode == 40
                cursorIndex += 1
                if cursorIndex > 5
                    cursorIndex = 0
                endif
            elseif inputKey.KeyCode == 13
                if inputKey.CharCode >= 49 && inputKey.CharCode <= 54
                    cursorIndex = inputKey.CharCode - 49
                endif
                selectionConfirmed = true
            elseif inputKey.KeyCode >= 49 && inputKey.KeyCode <= 54
                cursorIndex = inputKey.KeyCode - 49
                selectionConfirmed = true
            endif
            if cursorIndex >= 0 && cursorIndex <= 5
                selectedIndex = cursorIndex
            endif
            if selectionConfirmed
                confirmed = true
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
    endwhile
EndFunction


Function DrawMenu(Int selectedIndex)
    ClearHome()
    PrintLine("UNSTARTED QUEST MARKERS")
    PrintLine("")
    int optionStartRow = 3
    PrintMenuOption(selectedIndex, 0, "1. Mostrar o proximo ponto")
    PrintMenuOption(selectedIndex, 1, "2. Mostrar ate cinco pontos")
    PrintMenuOption(selectedIndex, 2, "3. Atualizar pontos ativos")
    PrintMenuOption(selectedIndex, 3, "4. Diagnosticar disponibilidade")
    PrintMenuOption(selectedIndex, 4, "5. Ocultar todos os pontos")
    PrintMenuOption(selectedIndex, 5, "6. Fechar")
    PrintLine("")
    PrintLine("Use cima/baixo e Enter para selecionar.")
    PrintLine("Teclas 1-6 selecionam diretamente.")
    PrintLine("Tab fecha a fita.")
    PrintLine("O objetivo indica a regiao de inicio.")
    PrintLine("Em interiores, pode marcar a entrada.")
    PrintLine("A busca confere 114 missoes; aguarde o aviso.")
    CursorMove(optionStartRow + selectedIndex, 1)
EndFunction


Function PrintMenuOption(Int selectedIndex, Int optionIndex, String label)
    if selectedIndex == optionIndex
        PrintLine("> " + label)
    else
        PrintLine("  " + label)
    endif
EndFunction
