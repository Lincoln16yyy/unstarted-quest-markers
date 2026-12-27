Scriptname UQM_QuestTrackerScript extends Quest
; =============================================================================
; Unstarted Quest Markers - QuestTrackerScript
; -----------------------------------------------------------------------------
; Script da Quest Controladora (UQM_QuestController).
;
; Regra de visibilidade de cada marcador neutro:
;   mostrar  = MarkersEnabled E (nao IsRunning) E (nao IsCompleted)
;   esconder = quest ativa OU quest concluida OU toggle global desligado
;
; Observacao de engine: Papyrus NAO permite ObjectReference/Quest dentro de
; um struct. Por isso os dados usam DOIS ARRAYS PARALELOS:
;   TargetQuests[i] <-> MapMarkers[i]
; Mantenha os dois arrays com o mesmo tamanho e na mesma ordem.
; Arrays de script suportam no maximo 128 elementos. Para mais de 128 quests,
; divida a lista em duas ou mais quests controladoras.
;
; Eventos usados:
;   OnInit             -> disparado quando a quest controladora inicia
;   OnTimer            -> refresh periodico leve (real time, padrao 20 s)
;   OnPlayerLoadGame   -> NAO chega aqui; o alias do jogador
;                         (UQM_PlayerAliasScript) chama HandlePlayerLoadGame()
;   OnMCMSettingChanged -> chamado pelo MCM 1.11 (acao CallFunction) no botao
;                         liga/desliga; tambem e possivel chamar via console.
; =============================================================================

; --- Configuracao (painel de propriedades da quest no Creation Kit) --------

; Quests monitoradas. Ordem identica a de MapMarkers.
Quest[] Property TargetQuests Auto Const

; Map Markers neutros posicionados no mundo. IMPORTANTE: no CK, cada um deve
; estar marcado como "Initially Disabled" e usar o mesmo Base Object generico
; (nome "Ponto de Interesse" e icone neutro). O script liga/desliga cada um.
ObjectReference[] Property MapMarkers Auto Const

; Intervalo do refresh automatico, em segundos reais. 15-30 s e um equilibrio
; leve entre CPU e tempo de reacao; nao use valores muito baixos.
float Property RefreshIntervalSeconds = 20.0 Auto Const

; Piso de seguranca para o intervalo (evita timer agressivo por engano).
float Property MinimumIntervalSeconds = 5.0 Auto Const

; Toggle geral (MCM 1.11). True = marcadores podem aparecer.
; Quando MCMEnabledGlobal estiver preenchido, esse GlobalValue do plugin e a
; fonte da verdade e sobrescreve MarkersEnabled a cada refresh.
bool Property MarkersEnabled = true Auto Hidden

; GlobalValue (GLOB) do plugin UQM.esp que guarda o estado do toggle do MCM
; (0 = desligado, 1 = ligado). Opcional: deixe vazio se nao usar o MCM.
GlobalVariable Property MCMEnabledGlobal Auto Const

; Liga logs detalhados no Papyrus log (papyrus.0.log). Use apenas em testes.
bool Property VerboseLog = false Auto Const

; ID interno do timer. Nao precisa mudar.
int Property TIMER_ID = 1 Auto Const

; Controller irmao (ex.: UQM_QuestControllerDLC no controller base). Quando
; preenchido, ForceRefresh() e OnMCMSettingChanged() tambem atualizam os
; marcadores do controller irmao na hora, sem esperar o timer dele.
UQM_QuestTrackerScript Property PeerController Auto Const


Event OnInit()
    Initialize()
EndEvent


; Configuracao inicial: aplica o estado atual e liga o timer.
Function Initialize()
    Log("Initialize() - entradas=" + TargetQuests.Length + " marcadores=" + MapMarkers.Length)
    if TargetQuests.Length != MapMarkers.Length
        Log("ERRO: TargetQuests e MapMarkers tem tamanhos diferentes. O excedente sera ignorado.")
    endif
    RefreshMarkers()
    RestartTimer()
EndFunction


; Chamado pelo script do alias do jogador quando um save e carregado.
; Reaplica o estado e reinicia o timer, porque timers nao sobrevivem ao load.
Function HandlePlayerLoadGame()
    Log("OnPlayerLoadGame - reaplicando marcadores.")
    CancelTimer(TIMER_ID)
    RefreshMarkers()
    RestartTimer()
EndFunction


; Inicia (ou reinicia) o timer de refresh. O intervalo nunca fica abaixo de
; MinimumIntervalSeconds.
Function RestartTimer()
    float interval = GetSafeInterval()
    StartTimer(interval, TIMER_ID)
    Log("Timer reiniciado: " + interval + " s")
EndFunction


Event OnTimer(int aiTimerID)
    if aiTimerID == TIMER_ID
        RefreshMarkers()
        ; StartTimer e one-shot: reagenda aqui.
        StartTimer(GetSafeInterval(), TIMER_ID)
    endif
EndEvent


; -----------------------------------------------------------------------------
; Nucleo da logica
; -----------------------------------------------------------------------------
; Percorre a lista e ajusta cada marcador conforme o estado da quest.
; So chama Enable()/Disable() quando o estado muda, para evitar trabalho extra.
Function RefreshMarkers()
    ; Se o GlobalValue do MCM existir, ele manda no toggle geral.
    if MCMEnabledGlobal != None
        MarkersEnabled = (MCMEnabledGlobal.GetValue() >= 0.5)
    endif

    int count = TargetQuests.Length
    if MapMarkers.Length < count
        count = MapMarkers.Length
    endif

    int shown = 0
    int hidden = 0
    int i = 0

    while i < count
        Quest q = TargetQuests[i]
        ObjectReference marker = MapMarkers[i]

        if q != None && marker != None
            ; Regra unica de visibilidade:
            ; neutro aparece somente se a missao ainda nao comecou nem terminou.
            bool shouldShow = MarkersEnabled && (!q.IsRunning()) && (!q.IsCompleted())

            if shouldShow
                if !marker.IsEnabled()
                    marker.Enable()
                endif
                shown += 1
            else
                if marker.IsEnabled()
                    marker.Disable()
                endif
                hidden += 1
            endif
        endif

        i += 1
    endwhile

    Log("Refresh: visiveis=" + shown + " ocultos=" + hidden + " total=" + count)
EndFunction


; Atualiza este controller e, se configurado, o controller irmao (DLC).
Function RefreshAll()
    RefreshMarkers()
    if PeerController != None
        PeerController.RefreshMarkers()
    endif
EndFunction


; Atualizacao manual (botao do MCM, holotape ou console: call UQM_QuestController.ForceRefresh).
Function ForceRefresh()
    Log("ForceRefresh() solicitado.")
    RefreshAll()
EndFunction


; Liga/desliga todos os marcadores neutros (toggle geral do MCM).
Function SetMarkersEnabled(bool enabled)
    MarkersEnabled = enabled
    Log("SetMarkersEnabled(" + enabled + ")")
    RefreshMarkers()
EndFunction


; Inverte o toggle geral.
Function ToggleMarkers()
    SetMarkersEnabled(!MarkersEnabled)
EndFunction


; Chamado pelo MCM 1.11 quando o jogador muda o toggle (acao CallFunction).
; O MCM ja gravou o novo valor no GlobalValue MCMEnabledGlobal.
Function OnMCMSettingChanged()
    Log("OnMCMSettingChanged() chamado pelo MCM.")
    RefreshAll()
EndFunction


; Log condicional com prefixo fixo, para filtrar no papyrus.0.log.
Function Log(string msg)
    if VerboseLog
        Debug.Trace("[UQM] " + msg)
    endif
EndFunction


; Helper: devolve o intervalo de refresh, respeitando o piso minimo.
float Function GetSafeInterval()
    if RefreshIntervalSeconds < MinimumIntervalSeconds
        return MinimumIntervalSeconds
    endif
    return RefreshIntervalSeconds
EndFunction
