Scriptname UQM_MCM extends MCMExtended
; =============================================================================
; Unstarted Quest Markers - Menu MCM (opcional)
; -----------------------------------------------------------------------------
; Requer o Mod Configuration Menu (MCM) instalado.
; Anexe este script a uma quest separada (UQM_MCMQuest), com Start Game Enabled
; ligado. No Creation Kit, preencha:
;   Tracker         -> UQM_QuestController (com UQM_QuestTrackerScript anexado)
;   ControllerQuest -> UQM_QuestController
;
; Este script usa as chaves de traducao do arquivo MCM/Translations/UQM_<lang>.txt.
; =============================================================================

UQM_QuestTrackerScript Property Tracker Auto Const Mandatory
Quest Property ControllerQuest Auto Const Mandatory

string[] Pages


Event OnConfigInit()
    ModName = "Unstarted Quest Markers"
    Pages = new string[1]
    Pages[0] = "Geral"
EndEvent


Event OnPageReset(string page)
    SetCursorFillMode(TOP_TO_BOTTOM)

    AddToggleOptionST("ToggleMarkers", "$UQM_TOGGLE_MARKERS", Tracker.MarkersEnabled)
    AddEmptyOption()
    AddTextOptionST("ForceRefresh", "$UQM_FORCE_REFRESH", "$UQM_RUN")
EndEvent


; --- Toggle geral ------------------------------------------------------------

State ToggleMarkers
    Event OnSelectST()
        Tracker.SetMarkersEnabled(!Tracker.MarkersEnabled)
        SetToggleOptionValueST(Tracker.MarkersEnabled)
    EndEvent

    Event OnDefaultST()
        Tracker.SetMarkersEnabled(true)
        SetToggleOptionValueST(true)
    EndEvent

    Event OnHighlightST()
        SetInfoText("$UQM_TOGGLE_MARKERS_INFO")
    EndEvent
EndState


; --- Botao de atualizacao manual ---------------------------------------------

State ForceRefresh
    Event OnSelectST()
        Tracker.ForceRefresh()
        ShowMessage("$UQM_REFRESH_DONE")
    EndEvent

    Event OnHighlightST()
        SetInfoText("$UQM_FORCE_REFRESH_INFO")
    EndEvent
EndState
