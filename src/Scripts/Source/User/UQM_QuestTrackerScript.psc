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
; O menu do terminal nativo e o MCM chamam as funcoes de controle dos marcadores.
;   - revela o ponto elegivel mais proximo ou preenche ate cinco vagas;
;   - remove pontos de quests com progresso ou concluidas;
;   - quests bloqueadas por faccao (gate), fora do mapa de DLC (Far Harbor ou
;     Nuka-World) ou com o NPC iniciador morto nao sao reveladas.
;
; Eventos:
;   OnInit             -> dispara quando a quest controladora inicia
;   OnTimer            -> refresh periodico leve (20 s)
;   OnPlayerLoadGame   -> chega no alias do jogador (UQM_PlayerAliasScript),
;                         que chama HandlePlayerLoadGame()
; =============================================================================

; --- Dados das quests (espelhados no UQM.esp) ------------------------------
Quest[] Property TargetQuests Auto Const
; Alvo (NPC/ref) de cada quest, na mesma ordem de TargetQuests.
; Usa Form porque o alvo pode ser um ator base (NPC_) e nao uma referencia.
Form[] Property TargetRefs Auto Const
float[] Property CoordsX Auto Const
float[] Property CoordsY Auto Const
float[] Property CoordsZ Auto Const
Worldspace[] Property QuestWorldspaces Auto Const
int[] Property FactionGate Auto Const
; Quest de gatilho (pre-requisito) de cada quest monitorada, na mesma ordem.
; 0/None = sem gatilho. Quando preenchido, a quest so e elegivel se o gatilho
; foi atingido (ver PrereqStage/PrereqNotStage).
Form[] Property PrereqQuests Auto Const
int[] Property PrereqStage Auto Const
int[] Property PrereqNotStage Auto Const
Form[] Property PrereqRelease Auto Const
Quest Property InstKickOutQuest Auto Const
GlobalVariable Property PlayerInstituteKickedOut Auto Const

; --- Faccao de cada gate (1=BoS, 2=Railroad, 3=Institute) -------------------
Faction Property BoSFaction Auto Const
Faction Property RailroadFaction Auto Const
Faction Property InstituteFaction Auto Const
Form Property QuestHolotape Auto Const

; --- Configuracao ------------------------------------------------------------
int Property MaxActive = 5 Auto Const
float Property RefreshIntervalSeconds = 20.0 Auto Const
float Property MinimumIntervalSeconds = 5.0 Auto Const
bool Property VerboseLog = false Auto Const
int Property TIMER_ID = 1 Auto Const

; --- Revisao dos dados (limpeza de saves antigos) ---------------------------
; Mude DataRevision no script e no plugin sempre que os alvos (aliases) mudarem
; de lugar. Saves antigos guardam os alvos da versao anterior do plugin; a
; quest e reiniciada uma vez para o jogo preencher os aliases de novo.
int Property DataRevision = 13 Auto Const
GlobalVariable Property DataRevisionGlobal Auto Const

; --- Estado (persistido no save) --------------------------------------------
bool[] Revealed
bool[] Shown
bool[] Eligible
bool initialized = false
bool markerStateReconciled = false
bool lastSelectionUsedFallback = false


Event OnInit()
    Initialize()
EndEvent


Function Initialize()
    MigrateLegacySave()
    EnsureInit()
    EnsureHolotape()
    RefreshMarkers()
    RestartTimer()
EndFunction


; Saves antigos guardam o alvo (alias) da versao do plugin que estava
; instalada. Quando a lista de quests muda de posicao, o rotulo novo pode
; aparecer em cima do alvo antigo (ex.: "Refugio 81" em cima da Daisy). Nesse
; caso cada alias e forcado de volta para o alvo correto do plugin atual.
bool Function MigrateLegacySave()
    if DataRevisionGlobal == None
        return false
    endif
    if DataRevisionGlobal.GetValueInt() >= DataRevision
        return false
    endif
    DataRevisionGlobal.SetValueInt(DataRevision)
    if !initialized
        ; Jogo novo (ou primeira instalacao): os aliases foram preenchidos
        ; agora com os dados atuais; so registra a revisao.
        return false
    endif
    int fixed = RepairAliases()
    Debug.Trace("[UQM] Save antigo: aliases corrigidos=" + fixed)
    return true
EndFunction


int Function RepairAliases()
    if TargetRefs == None
        return 0
    endif
    int count = TargetQuests.Length
    if TargetRefs.Length < count
        count = TargetRefs.Length
    endif
    int fixed = 0
    int i = 0
    while i < count
        ReferenceAlias a = (GetAlias(i + 1)) as ReferenceAlias
        ; TargetRefs pode ser ObjectReference (alvo de local) ou ActorBase (NPC).
        ; Apenas referencias de objeto podem ser forcadas no alias; NPCs sao
        ; preenchidos pelo motor do jogo.
        Form wantForm = TargetRefs[i]
        ObjectReference want = wantForm as ObjectReference
        if a != None && want != None && a.GetReference() != want
            a.Clear()
            a.ForceRefTo(want)
            fixed += 1
        endif
        i += 1
    endwhile
    return fixed
EndFunction


Function EnsureInit()
    if initialized && Revealed != None && Shown != None && Eligible != None
        if Revealed.Length == TargetQuests.Length && Shown.Length == TargetQuests.Length && Eligible.Length == TargetQuests.Length
            return
        endif
    endif
    int count = TargetQuests.Length
    Revealed = new bool[count]
    Shown = new bool[count]
    Eligible = new bool[count]
    ; Forca o RefreshMarkers a limpar objetivos antigos quando a lista de
    ; quests mudou (ex.: atualizacao do plugin com menos entradas).
    markerStateReconciled = false
    initialized = true
EndFunction


; Chamado pelo script do alias do jogador quando um save e carregado.
Function HandlePlayerLoadGame()
    MigrateLegacySave()
    EnsureInit()
    EnsureHolotape()
    CancelTimer(TIMER_ID)
    RefreshMarkers()
    RestartTimer()
EndFunction


Function EnsureHolotape()
    if QuestHolotape == None
        Debug.Trace("[UQM] ERROR: QuestHolotape property is not set.")
        return
    endif
    Actor p = Game.GetPlayer()
    if p != None && p.GetItemCount(QuestHolotape) == 0
        p.AddItem(QuestHolotape, 1, true)
        Debug.Notification("UQM: fita de controle adicionada ao Pip-Boy.")
    endif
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
    if TargetQuests == None || Revealed == None || Shown == None || Eligible == None
        return
    endif
    bool resetDisplayedObjectives = !markerStateReconciled
    int count = TargetQuests.Length
    int visibleCount = 0
    int i = 0
    while i < count
        Eligible[i] = IsAvailable(i)
        bool avail = Eligible[i]
        if Revealed[i] && !avail
            Revealed[i] = false
        endif
        if Revealed[i] && avail && visibleCount < MaxActive
            if !Shown[i]
                SetObjectiveDisplayed(i, true)
                Shown[i] = true
            endif
            visibleCount += 1
        else
            if Revealed[i] && visibleCount >= MaxActive
                Revealed[i] = false
            endif
            if resetDisplayedObjectives || Shown[i]
                SetObjectiveDisplayed(i, false)
            endif
            Shown[i] = false
        endif
        i += 1
    endwhile
    markerStateReconciled = true
    Log("Refresh: visiveis=" + visibleCount + " total=" + count)
EndFunction


; Chamado pelo menu Pip-Boy ou pelo MCM: revela o ponto elegivel mais proximo.
Function RevealNext()
    MigrateLegacySave()
    EnsureInit()
    EnsureHolotape()
    Debug.Notification("UQM: verificando " + TargetQuests.Length + " missoes; aguarde.")
    RefreshMarkers()
    int active = CountActive()
    if active >= MaxActive
        Debug.Notification("UQM: ja ha " + MaxActive + " pontos ativos.")
        return
    endif

    if RevealNearest()
        active = CountActive()
        if lastSelectionUsedFallback
            Debug.Notification("Ponto em outra regiao (" + active + "/" + MaxActive + "). O objetivo mostra o local.")
            return
        endif
        Debug.Notification("Ponto de inicio revelado (" + active + "/" + MaxActive + ").")
    else
        Debug.Notification("UQM: nenhuma missao elegivel disponivel.")
    endif
EndFunction


; Chamado pelo menu Pip-Boy ou pelo MCM: preenche vagas, ate o limite de cinco.
Function RevealFive()
    MigrateLegacySave()
    EnsureInit()
    EnsureHolotape()
    Debug.Notification("UQM: verificando " + TargetQuests.Length + " missoes para achar ate cinco pontos; aguarde.")
    RefreshMarkers()
    int initial = CountActive()
    if initial >= MaxActive
        Debug.Notification("UQM: ja ha " + MaxActive + " pontos ativos.")
        return
    endif

    int revealedCount = 0
    int active = initial
    bool usedFallback = false
    bool canReveal = true
    while active < MaxActive && canReveal
        if RevealNearest()
            revealedCount += 1
            active += 1
            if lastSelectionUsedFallback
                usedFallback = true
            endif
        else
            canReveal = false
        endif
    endwhile

    active = CountActive()
    if revealedCount == 0
        Debug.Notification("UQM: nenhuma missao elegivel disponivel.")
    elseif usedFallback
        Debug.Notification("UQM: " + revealedCount + " ponto(s); ha local(is) em outra regiao. Confira o objetivo.")
    else
        Debug.Notification("UQM: " + revealedCount + " ponto(s) revelado(s), " + active + "/" + MaxActive + " ativos.")
    endif
EndFunction


bool Function RevealNearest()
    lastSelectionUsedFallback = false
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
    int fallback = -1
    float bestDist = 0.0
    int i = 0
    while i < count
        if !Revealed[i] && Eligible[i]
            if fallback < 0
                fallback = i
            endif
            if pws != None && i < QuestWorldspaces.Length && i < CoordsX.Length && i < CoordsY.Length && QuestWorldspaces[i] == pws
                float dx = CoordsX[i] - px
                float dy = CoordsY[i] - py
                float d = dx * dx + dy * dy
                if best < 0 || d < bestDist
                    best = i
                    bestDist = d
                endif
            endif
        endif
        i += 1
    endwhile

    if best < 0
        best = fallback
        lastSelectionUsedFallback = best >= 0
    else
        lastSelectionUsedFallback = false
    endif
    if best < 0
        return false
    endif

    Revealed[best] = true
    SetObjectiveDisplayed(best, true)
    Shown[best] = true
    Log("RevealNext: indice=" + best + " quest=" + TargetQuests[best])
    return true
EndFunction


Function ForceRefresh()
    MigrateLegacySave()
    EnsureHolotape()
    Debug.Notification("UQM: atualizando os pontos ativos; aguarde.")
    RefreshMarkers()
    Debug.Notification("UQM: marcadores atualizados.")
EndFunction


Function DiagnoseAvailability()
    MigrateLegacySave()
    EnsureHolotape()
    Debug.Notification("UQM: conferindo a disponibilidade das missoes; aguarde.")
    if TargetQuests == None
        Debug.Notification("UQM: lista de quests nao carregou.")
        Debug.Trace("[UQM] Diagnose: TargetQuests is None")
        return
    endif

    int missingQuest = 0
    int startedQuest = 0
    int completedQuest = 0
    int factionBlocked = 0
    int mapBlocked = 0
    int prereqBlocked = 0
    int banishBlocked = 0
    int emptyAlias = 0
    int deadActor = 0
    int disabledActor = 0
    int hiddenByDesign = 0
    int available = 0
    string emptyAliasIndices = ""
    int i = 0
    while i < TargetQuests.Length
        if IsAvailable(i)
            available += 1
        else
            Quest q = TargetQuests[i]
            if q == None
                missingQuest += 1
            elseif IsHiddenQuest(q)
                hiddenByDesign += 1
            elseif q.IsCompleted()
                completedQuest += 1
            elseif q == InstKickOutQuest
                if PlayerInstituteKickedOut == None || PlayerInstituteKickedOut.GetValueInt() == 0
                    banishBlocked += 1
                else
                    startedQuest += 1
                endif
            elseif q.GetStage() > 0
                startedQuest += 1
            elseif !FactionAllowed(i)
                factionBlocked += 1
            elseif !MapAllows(i)
                mapBlocked += 1
            else
                ; pre-requisito
                if !PrereqAllows(i)
                    prereqBlocked += 1
                else
                    ReferenceAlias a = (GetAlias(i + 1)) as ReferenceAlias
                    if a == None || a.GetReference() == None
                        emptyAlias += 1
                        if emptyAliasIndices == ""
                            emptyAliasIndices = "" + i
                        else
                            emptyAliasIndices += "," + i
                        endif
                    else
                        Actor act = a.GetReference() as Actor
                        if act != None
                            if act.IsDead()
                                deadActor += 1
                            elseif act.IsDisabled()
                                disabledActor += 1
                            else
                                ; disponivel segundo IsAvailable, mas nao contado: inconsistencia
                                available += 1
                            endif
                        else
                            ; alvo nao e ator: tratar como disponivel
                            available += 1
                        endif
                    endif
                endif
            endif
        endif
        i += 1
    endwhile

    Debug.Notification("UQM diag: eleg " + available + ", ini " + startedQuest + ", concl " + completedQuest + ", fac " + factionBlocked + ", mapa " + mapBlocked + ", prereq " + prereqBlocked + ", banido " + banishBlocked + ", desativada " + hiddenByDesign + ", alias " + emptyAlias + ", morto " + deadActor + ", desab " + disabledActor + ", None " + missingQuest + ".")
    Debug.Trace("[UQM] Diagnose: total=" + TargetQuests.Length + " available=" + available + " missingQuest=" + missingQuest + " started=" + startedQuest + " completed=" + completedQuest + " factionBlocked=" + factionBlocked + " mapBlocked=" + mapBlocked + " prereqBlocked=" + prereqBlocked + " banishBlocked=" + banishBlocked + " hiddenByDesign=" + hiddenByDesign + " emptyAlias=" + emptyAlias + " deadActor=" + deadActor + " disabledActor=" + disabledActor)
    Debug.Trace("[UQM] Empty alias indices: " + emptyAliasIndices)
EndFunction

Function HideAll()
    MigrateLegacySave()
    EnsureInit()
    EnsureHolotape()
    Debug.Notification("UQM: removendo os marcadores ativos; aguarde.")
    int i = 0
    while i < TargetQuests.Length
        if Shown[i]
            SetObjectiveDisplayed(i, false)
            Shown[i] = false
        endif
        Revealed[i] = false
        i += 1
    endwhile
    Debug.Notification("UQM: todos os pontos foram ocultados.")
EndFunction


int Function CountActive()
    int n = 0
    int i = 0
    while i < TargetQuests.Length
        if Revealed[i] && Eligible[i]
            n += 1
        endif
        i += 1
    endwhile
    return n
EndFunction


; Quest pode receber ponto? Precisa: sem progresso, nao concluida, faccao
; compativel, alias preenchido e NPC iniciador vivo.
bool Function IsAvailable(int i)
    if i < 0 || i >= TargetQuests.Length
        return false
    endif
    Quest q = TargetQuests[i]
    if q == None || q.IsCompleted()
        return false
    endif
    if IsHiddenQuest(q)
        return false
    endif
    if q == InstKickOutQuest
        if PlayerInstituteKickedOut == None || PlayerInstituteKickedOut.GetValueInt() == 0
            return false
        endif
    elseif q.GetStage() > 0
        return false
    endif
    if !FactionAllowed(i)
        return false
    endif
    if !MapAllows(i)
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
    if act != None
        if act.IsDead()
            return false
        endif
        if act.IsDisabled()
            return false
        endif
    endif
    if !PrereqAllows(i)
        return false
    endif
    return true
EndFunction


; Quests que nao devem ser recomendadas (a entrada fica na lista so para
; preservar os indices dos saves):
;   - DLC03Acadia_Institute (01013F3A, Forbidden Knowledge): iniciada por
;     script ao fim de DLC03MQ01. O Dr. Moseley so e colocado no Instituto
;     quando a missao comeca; antes disso o marcador aponta para um lugar
;     vazio.
;   - FFDiamondCity10 (001764DF, In Sheep's Clothing): a missao comeca sozinha
;     no fim de jogo; antes disso o marcador aponta para o Danny Sullivan
;     guarda do portao, que so fala frases genericas. Quando a missao comeca,
;     ele e ferido e movido para perto da prefeitura.
;   - FFDiamondCity09 (00145676, Wedding Day): a missao e iniciada pelo Story
;     Manager (no FFDiamondCity09QuestNode), nao por dialogo. Antes disso a
;     Miss Edna so tem falas da escola; quando a missao comeca, ela e movida
;     para a capela e a cena do casamento roda.
bool Function IsHiddenQuest(Quest q)
    if q == None
        return false
    endif
    Quest hideCoast = Game.GetFormFromFile(0x01013F3A, "DLCCoast.esm") as Quest
    if hideCoast != None && q == hideCoast
        return true
    endif
    Quest hideDanny = Game.GetFormFromFile(0x001764DF, "Fallout4.esm") as Quest
    if hideDanny != None && q == hideDanny
        return true
    endif
    Quest hideEdna = Game.GetFormFromFile(0x00145676, "Fallout4.esm") as Quest
    return hideEdna != None && q == hideEdna
EndFunction


; Indice do plugin de um Form no load order (0 = Fallout4.esm).
int Function PluginIndex(Form f)
    if f == None
        return 0
    endif
    return f.GetFormID() / 16777216
EndFunction


; Quests de outro mapa (Far Harbor, Nuka-World): a worldspace da quest e de
; um plugin de DLC (indice de load order maior que zero). A quest so e
; recomendada quando o jogador esta nesse mapa: na mesma worldspace, em outra
; worldspace do mesmo DLC ou em uma Location do mesmo DLC (cobre interiores
; como Acadia, Nucleo, Vault 118 e Nuka-Town). Quests do Commonwealth, Diamond
; City e Goodneighbor (indice 0) nao sao restringidas.
bool Function MapAllows(int i)
    if QuestWorldspaces == None || i >= QuestWorldspaces.Length
        return true
    endif
    Worldspace qws = QuestWorldspaces[i]
    int mapIndex = PluginIndex(qws)
    if mapIndex == 0
        return true
    endif
    Actor p = Game.GetPlayer()
    if p == None
        return false
    endif
    Worldspace pws = p.GetWorldSpace()
    if pws != None
        if pws == qws || PluginIndex(pws) == mapIndex
            return true
        endif
    endif
    Location loc = p.GetCurrentLocation()
    if loc != None && PluginIndex(loc) == mapIndex
        return true
    endif
    return false
EndFunction


; Gatilho (pre-requisito): a quest so e recomendada depois que o gatilho
; for atingido. PrereqStage > 0 exige esse estagio concluido na quest
; gatilho; PrereqStage == -1 exige a quest gatilho concluida; 0 = sem
; exigencia positiva. PrereqNotStage > 0 bloqueia a partir desse estagio.
; PrereqRelease: se a quest de liberacao estiver rodando (ex.: BoS302B,
; Tactical Thinking), a quest monitorada fica bloqueada ate a liberacao
; terminar. Isso cobre saves antigos cujo gatilho gravado ainda e outro.
bool Function PrereqAllows(int i)
    if PrereqQuests == None || i >= PrereqQuests.Length
        return true
    endif
    Quest pq = PrereqQuests[i] as Quest
    if pq != None
        int rs = 0
        if PrereqStage != None && i < PrereqStage.Length
            rs = PrereqStage[i]
        endif
        int rns = 0
        if PrereqNotStage != None && i < PrereqNotStage.Length
            rns = PrereqNotStage[i]
        endif
        if rs == -1
            if !pq.IsCompleted()
                return false
            endif
        elseif rs > 0
            if !pq.GetStageDone(rs)
                return false
            endif
        endif
        if rns > 0 && pq.GetStageDone(rns)
            bool released = false
            if PrereqRelease != None && i < PrereqRelease.Length
                Quest rel = PrereqRelease[i] as Quest
                if rel != None && rel.IsCompleted()
                    released = true
                endif
            endif
            if !released
                return false
            endif
        endif
    endif
    if PrereqRelease != None && i < PrereqRelease.Length
        Quest activeRelease = PrereqRelease[i] as Quest
        if activeRelease != None && activeRelease.IsRunning()
            return false
        endif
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
