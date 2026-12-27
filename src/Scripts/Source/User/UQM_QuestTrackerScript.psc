Scriptname UQM_QuestTrackerScript extends Quest
; =============================================================================
; Unstarted Quest Markers - QuestTrackerScript (v2)
; -----------------------------------------------------------------------------
; Quest controladora unica (UQM_QuestController, tipo Misc).
;
; Nao usa MapMarkers nem locais descobriveis. Cada quest monitorada tem um
; objetivo (QOBJ) "Ponto de Interesse" que aponta para um alias preenchido com
; o NPC/objeto que inicia a quest. O jogo mostra o marcador flutuante de
; objetivo (inclusive na porta quando o alvo esta dentro de um interior).
;
; O holotape (UQM_Holotape) chama RevealNext():
;   - mostra no maximo MaxActive (5) pontos por vez;
;   - cada uso revela mais um ponto, o mais perto do jogador;
;   - quando a quest real comeca ou termina, o ponto some e libera a vaga;
;   - quests bloqueadas por faccao (gate) ou com o NPC iniciador morto nao
;     sao reveladas.
;
; Eventos:
;   OnInit             -> dispara quando a quest controladora inicia
;   OnTimer            -> refresh periodico leve (20 s)
;   OnPlayerLoadGame   -> chega no alias do jogador (UQM_PlayerAliasScript),
;                         que chama HandlePlayerLoadGame()
; =============================================================================

; --- Dados das quests (espelhados no UQM.esp) ------------------------------
Quest[] Property TargetQuests Auto Const
float[] Property CoordsX Auto Const
float[] Property CoordsY Auto Const
float[] Property CoordsZ Auto Const
Worldspace[] Property QuestWorldspaces Auto Const
int[] Property FactionGate Auto Const

; --- Faccao de cada gate (1=BoS, 2=Railroad, 3=Institute) -------------------
Faction Property BoSFaction Auto Const
Faction Property RailroadFaction Auto Const
Faction Property InstituteFaction Auto Const

; --- Configuracao ------------------------------------------------------------
int Property MaxActive = 5 Auto Const
float Property RefreshIntervalSeconds = 20.0 Auto Const
float Property MinimumIntervalSeconds = 5.0 Auto Const
bool Property VerboseLog = false Auto Const
int Property TIMER_ID = 1 Auto Const
Form Property HolotapeForm Auto Const

; --- Estado (persistido no save) --------------------------------------------
bool[] Revealed
bool[] Shown
bool initialized = false


Event OnInit()
    Initialize()
EndEvent


Function Initialize()
    EnsureInit()
    GiveHolotape()
    RefreshMarkers()
    RestartTimer()
EndFunction


Function EnsureInit()
    if initialized && Revealed != None && Shown != None
        if Revealed.Length == TargetQuests.Length && Shown.Length == TargetQuests.Length
            return
        endif
    endif
    int count = TargetQuests.Length
    Revealed = new bool[count]
    Shown = new bool[count]
    initialized = true
EndFunction


Function GiveHolotape()
    if HolotapeForm == None
        return
    endif
    Actor player = Game.GetPlayer()
    if player != None && player.GetItemCount(HolotapeForm) < 1
        player.AddItem(HolotapeForm, 1, true)
    endif
EndFunction


; Chamado pelo script do alias do jogador quando um save e carregado.
Function HandlePlayerLoadGame()
    EnsureInit()
    GiveHolotape()
    CancelTimer(TIMER_ID)
    RefreshMarkers()
    RestartTimer()
EndFunction


Function RestartTimer()
    float interval = GetSafeInterval()
    StartTimer(interval, TIMER_ID)
    Log("Timer reiniciado: " + interval + " s")
EndFunction


Event OnTimer(int aiTimerID)
    if aiTimerID == TIMER_ID
        RefreshMarkers()
        StartTimer(GetSafeInterval(), TIMER_ID)
    endif
EndEvent


; -----------------------------------------------------------------------------
; Marcadores (objetivos)
; -----------------------------------------------------------------------------
Function RefreshMarkers()
    EnsureInit()
    int count = TargetQuests.Length
    int visibleCount = 0
    int i = 0
    while i < count
        bool avail = IsAvailable(i)
        if Revealed[i] && !avail
            Revealed[i] = false
        endif
        if Revealed[i] && avail
            if !Shown[i]
                SetObjectiveDisplayed(i, true)
                Shown[i] = true
            endif
            visibleCount += 1
        else
            if Shown[i]
                SetObjectiveDisplayed(i, false)
                Shown[i] = false
            endif
        endif
        i += 1
    endwhile
    Log("Refresh: visiveis=" + visibleCount + " total=" + count)
EndFunction


; Chamado pelo holotape: revela o proximo ponto disponivel (o mais perto do
; jogador), respeitando o limite de MaxActive pontos ativos.
Function RevealNext()
    EnsureInit()
    RefreshMarkers()
    int active = CountActive()
    if active >= MaxActive
        Debug.Notification("Ponto de Interesse: limite de " + MaxActive + " pontos ativos.")
        return
    endif

    Actor p = Game.GetPlayer()
    Worldspace pws = None
    float px = 0.0
    float py = 0.0
    if p != None
        pws = p.GetWorldSpace()
        px = p.GetPositionX()
        py = p.GetPositionY()
    endif

    int count = TargetQuests.Length
    int best = -1
    float bestDist = 0.0
    int i = 0
    while i < count
        if !Revealed[i] && IsAvailable(i)
            float d = 999999999999.0
            if pws != None && i < QuestWorldspaces.Length && QuestWorldspaces[i] == pws
                float dx = CoordsX[i] - px
                float dy = CoordsY[i] - py
                d = dx * dx + dy * dy
            endif
            if best < 0 || d < bestDist
                best = i
                bestDist = d
            endif
        endif
        i += 1
    endwhile

    if best < 0
        Debug.Notification("Ponto de Interesse: nenhuma missao disponivel.")
        return
    endif

    Revealed[best] = true
    RefreshMarkers()
    Debug.Notification("Ponto de Interesse revelado (" + CountActive() + "/" + MaxActive + ").")
    Log("RevealNext: indice=" + best + " quest=" + TargetQuests[best])
EndFunction


int Function CountActive()
    int n = 0
    int i = 0
    while i < TargetQuests.Length
        if Revealed[i] && IsAvailable(i)
            n += 1
        endif
        i += 1
    endwhile
    return n
EndFunction


; Quest pode receber ponto? Precisa: nao rodando, nao concluida, faccao
; compativel, alias preenchido e NPC iniciador vivo.
bool Function IsAvailable(int i)
    if i < 0 || i >= TargetQuests.Length
        return false
    endif
    Quest q = TargetQuests[i]
    if q == None || q.IsRunning() || q.IsCompleted()
        return false
    endif
    if !FactionAllowed(i)
        return false
    endif
    ReferenceAlias a = (GetAlias(i + 1)) as ReferenceAlias
    if a == None
        return false
    endif
    ObjectReference ref = a.GetReference()
    if ref == None
        return false
    endif
    Actor act = ref as Actor
    if act != None && act.IsDead()
        return false
    endif
    return true
EndFunction


bool Function FactionAllowed(int i)
    int gate = 0
    if FactionGate != None && i < FactionGate.Length
        gate = FactionGate[i]
    endif
    if gate == 0
        return true
    endif
    Actor p = Game.GetPlayer()
    if p == None
        return false
    endif
    if gate == 1
        return IsMember(p, BoSFaction)
    elseif gate == 2
        return IsMember(p, RailroadFaction)
    elseif gate == 3
        return IsMember(p, InstituteFaction)
    endif
    return true
EndFunction


bool Function IsMember(Actor p, Faction f)
    if p == None || f == None
        return false
    endif
    return p.IsInFaction(f) && p.GetFactionRank(f) >= 0
EndFunction


float Function GetSafeInterval()
    if RefreshIntervalSeconds < MinimumIntervalSeconds
        return MinimumIntervalSeconds
    endif
    return RefreshIntervalSeconds
EndFunction


Function Log(string msg)
    if VerboseLog
        Debug.Trace("[UQM] " + msg)
    endif
EndFunction
