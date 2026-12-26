Scriptname UQM_PlayerAliasScript extends ReferenceAlias
; =============================================================================
; Unstarted Quest Markers - Player Alias Script
; -----------------------------------------------------------------------------
; Anexe este script ao alias do jogador (ReferenceAlias -> PlayerRef) na quest
; controladora UQM_QuestController. O evento OnPlayerLoadGame so e entregue a
; scripts de ReferenceAlias do jogador; aqui ele apenas repassa a chamada para
; o script da quest controladora.
; =============================================================================

Event OnPlayerLoadGame()
    UQM_QuestTrackerScript tracker = (GetOwningQuest() as UQM_QuestTrackerScript)
    if tracker != None
        tracker.HandlePlayerLoadGame()
    endif
EndEvent
