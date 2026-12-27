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
        PrintLine("Digite qualquer tecla e pressione Enter para fechar.")
        ReadLine(1, "")
        End()
        return
    endif

    ClearHome()
    PrintLine("UNSTARTED QUEST MARKERS")
    PrintLine("")
    PrintLine("1 - Mostrar o proximo ponto")
    PrintLine("5 - Mostrar ate cinco pontos")
    PrintLine("R - Atualizar pontos ativos")
    PrintLine("D - Diagnosticar disponibilidade")
    PrintLine("H - Ocultar todos os pontos")
    PrintLine("X - Fechar")
    PrintLine("")
    PrintLine("Digite a tecla da opcao e pressione Enter.")
    Print("> ")

    String selectedOption = ReadLine(1, "")
    if menuShuttingDown
        return
    endif
    Debug.Trace("[UQM] Menu input: '" + selectedOption + "'")
    if selectedOption == ""
        menuShuttingDown = true
        End()
        return
    endif

    if selectedOption == "1"
        Tracker.RevealNext()
    elseif selectedOption == "5"
        Tracker.RevealFive()
    elseif selectedOption == "r" || selectedOption == "R"
        Tracker.ForceRefresh()
    elseif selectedOption == "d" || selectedOption == "D"
        Tracker.DiagnoseAvailability()
    elseif selectedOption == "h" || selectedOption == "H"
        Tracker.HideAll()
    elseif selectedOption == "x" || selectedOption == "X" || selectedOption == "c" || selectedOption == "C"
        menuShuttingDown = true
        End()
        return
    else
        Debug.Notification("UQM: opcao invalida.")
        menuShuttingDown = true
        End()
        return
    endif

    if !menuShuttingDown
        Dispatch("ShowMenu", None, None, None, None, None, None)
    endif
EndFunction
