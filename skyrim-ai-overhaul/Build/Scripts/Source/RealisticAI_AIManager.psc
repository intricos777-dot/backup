Scriptname RealisticAI_AIManager extends Form




Config RealisticAI_Config

Actor Property PlayerRef Auto
FormList Property ManagedActors Auto
FormList Property ExcludedActors Auto

Int AIUpdateInterval = 5
Int MaxActorsPerFrame = 20
Bool bDebugMode = False
Bool bEnabled = True

EventManager Property EventMgr Auto
CombatStyleManager Property CombatMgr Auto
DetectionManager Property DetectionMgr Auto
ScheduleManager Property ScheduleMgr Auto
DialogueManager Property DialogueMgr Auto
RelationshipManager Property RelationshipMgr Auto

Int CurrentFrameActorIndex = 0
Float LastUpdateTime = 0.0

Function Initialize()
    RealisticAI_DebugLogger.Log("RealisticAI: AIManager initializing...")
    EventMgr = RealisticAI_EventManager.GetInstance()
    CombatMgr = CombatStyleManager.GetInstance()
    DetectionMgr = DetectionManager.GetInstance()
    ScheduleMgr = ScheduleManager.GetInstance()
    DialogueMgr = DialogueManager.GetInstance()
    RelationshipMgr = RelationshipManager.GetInstance()
    
    EventMgr.RegisterForEvent("OnActorLoad", "OnActorLoaded")
    EventMgr.RegisterForEvent("OnActorUnload", "OnActorUnloaded")
    EventMgr.RegisterForEvent("OnCombatStart", "OnCombatStarted")
    EventMgr.RegisterForEvent("OnCombatEnd", "OnCombatEnded")
    EventMgr.RegisterForEvent("OnDetectionChange", "OnDetectionChanged")
    EventMgr.RegisterForEvent("OnDialogueStart", "OnDialogueStarted")
    EventMgr.RegisterForEvent("OnRelationshipChange", "OnRelationshipChanged")
    
    RealisticAI_DebugLogger.Log("RealisticAI: AIManager initialized")
EndFunction

Function OnUpdate()
    if !bEnabled
        return
    EndIf
    
    Float currentTime = Utility.GetCurrentRealTime()
    if currentTime - LastUpdateTime < AIUpdateInterval
        return
    EndIf
    LastUpdateTime = currentTime
    
    UpdateActors()
EndFunction

Function UpdateActors()
    Int count = ManagedActors.GetSize()
    if count == 0
        return
    EndIf
    
    Int processed = 0
    while processed < MaxActorsPerFrame && CurrentFrameActorIndex < count
        Actor actor = ManagedActors.GetAt(CurrentFrameActorIndex) as Actor
        CurrentFrameActorIndex += 1
        processed += 1
        
        if actor == None || !actor.IsValid() || actor.IsDead() || ExcludedActors.Find(actor) >= 0
            continue
        EndIf
        
        ProcessActorAI(actor)
    EndWhile
    
    if CurrentFrameActorIndex >= count
        CurrentFrameActorIndex = 0
    EndIf
EndFunction

Function ProcessActorAI(Actor actor)
    if bDebugMode
        RealisticAI_DebugLogger.Log("RealisticAI: Processing AI for " + actor.GetName())
    EndIf
    
    CombatMgr.UpdateCombatAI(actor)
    DetectionMgr.UpdateDetection(actor)
    ScheduleMgr.UpdateSchedule(actor)
    DialogueMgr.UpdateDialogue(actor)
    RelationshipMgr.UpdateRelationships(actor)
EndFunction

Event OnActorLoaded(Actor actor)
    if actor != None && actor.IsValid() && !actor.IsDead() && ExcludedActors.Find(actor) < 0
        ManagedActors.Add(actor)
        InitializeActorAI(actor)
    EndIf
EndEvent

Event OnActorUnloaded(Actor actor)
    ManagedActors.Remove(actor)
EndEvent

Event OnCombatStarted(Actor actor, Actor target)
    CombatMgr.OnCombatStart(actor, target)
EndEvent

Event OnCombatEnded(Actor actor)
    CombatMgr.OnCombatEnd(actor)
EndEvent

Event OnDetectionChanged(Actor actor, Actor target, Int detectionLevel)
    DetectionMgr.OnDetectionChange(actor, target, detectionLevel)
EndEvent

Event OnDialogueStarted(Actor actor, Actor target)
    DialogueMgr.OnDialogueStart(actor, target)
EndEvent

Event OnRelationshipChanged(Actor actor, Actor target, Float change)
    RelationshipMgr.OnRelationshipChange(actor, target, change)
EndEvent

Function InitializeActorAI(Actor actor)
    CombatMgr.InitializeActor(actor)
    DetectionMgr.InitializeActor(actor)
    ScheduleMgr.InitializeActor(actor)
    DialogueMgr.InitializeActor(actor)
    RelationshipMgr.InitializeActor(actor)
EndFunction

Function SetDebugMode(Bool enabled)
    bDebugMode = enabled
    RealisticAI_DebugLogger.SetEnabled(enabled)
EndFunction

Function SetEnabled(Bool enabled)
    bEnabled = enabled
EndFunction

Function GetManagedActorCount() Global
    return ManagedActors.GetSize()
EndFunction