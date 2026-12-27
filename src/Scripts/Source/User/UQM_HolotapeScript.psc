Scriptname UQM_HolotapeScript extends ObjectReference
; =============================================================================
; Unstarted Quest Markers - HolotapeScript
; -----------------------------------------------------------------------------
; Script do holotape UQM_Holotape (NOTE 03000811 no UQM.esp).
; Cada vez que o jogador usa o holotape no Pip-Boy, RevealNext() revela mais
; um "Ponto de Interesse" (ate o limite de 5 ativos).
; =============================================================================

UQM_QuestTrackerScript Property Tracker Auto Const


Event OnHolotapePlay(ObjectReference akTerminalRef)
    if Tracker != None
        Tracker.RevealNext()
    endif
EndEvent
