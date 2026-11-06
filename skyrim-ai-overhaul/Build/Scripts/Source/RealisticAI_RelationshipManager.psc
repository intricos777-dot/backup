Scriptname RealisticAI_RelationshipManager extends Form

RelationshipManager Property Instance Auto Hidden

Actor[] RelationshipData_ActorA

Actor[] RelationshipData_ActorB

Float[] RelationshipData_Strength

Float[] RelationshipData_Trust

Float[] RelationshipData_Respect

Float[] RelationshipData_Familiarity

Float[] RelationshipData_LastInteractionTime

Int[] RelationshipData_InteractionCount

Bool[] RelationshipData_bIsFriend

Bool[] RelationshipData_bIsRival

Bool[] RelationshipData_bIsFamily
Float RelationshipDecayRate = 0.001
Float MaxRelationship = 100.0
Float MinRelationship = -100.0
Float GainPerFavor = 5.0
Float LossPerHostile = -10.0

RelationshipManager Function GetInstance() Global
    if Instance == None
        Instance = RelationshipManager.CreateInstance()
    EndIf
    return Instance
EndFunction

Function InitializeActor(Actor actor)
    if actor == None || !actor.IsValid()
        return
    EndIf
    RealisticAI_DebugLogger.Log("RelationshipManager: Initialized tracking for " + actor.GetName())
EndFunction

Function UpdateRelationships(Actor actor)
    if actor == None || !actor.IsValid()
        return
    EndIf
    
    ApplyRelationshipDecay(actor)
EndFunction

Float Function GetRelationshipStrength(Actor actorA, Actor actorB) Global
    Int idx = FindRelationshipIndex(actorA, actorB)
    if idx >= 0
        return RelationshipData_Strength[idx]
    EndIf
    return GetDefaultRelationship(actorA, actorB)
EndFunction

Float Function GetDefaultRelationship(Actor actorA, Actor actorB) Global
    Int factionRank = actorA.GetFactionRank(actorB.GetFaction())
    if factionRank > 0
        return 30.0
    ElseIf factionRank < 0
        return -30.0
    EndIf
    
    if actorA.GetRelationshipRank(actorB) > 0
        return 50.0
    ElseIf actorA.GetRelationshipRank(actorB) < 0
        return -50.0
    EndIf
    
    return 0.0
EndFunction

Function ModifyRelationship(Actor actorA, Actor actorB, Float delta)
    if actorA == None || actorB == None || actorA == actorB
        return
    EndIf
    
    Int idx = FindRelationshipIndex(actorA, actorB)
    
    if idx < 0
        Actor rel_ActorA
        Actor rel_ActorB
        Float rel_Strength
        Float rel_Trust
        Float rel_Respect
        Float rel_Familiarity
        Float rel_LastInteractionTime
        Int rel_InteractionCount
        Bool rel_bIsFriend
        Bool rel_bIsRival
        Bool rel_bIsFamily
        rel_ActorA = actorA
        rel_ActorB = actorB
        rel_Strength = GetDefaultRelationship(actorA, actorB)
        rel_Trust = 0.0
        rel_Respect = 0.0
        rel_Familiarity = 0.0
        rel_LastInteractionTime = Utility.GetCurrentRealTime()
        rel_InteractionCount = 0
        rel_bIsFriend = False
        rel_bIsRival = False
        rel_bIsFamily = False
        idx = Relationships.Length
        Relationships.Add(rel)
    EndIf
    
    RelationshipData rel = Relationships[idx]
    rel_Strength = ClampFloat(rel_Strength + delta, MinRelationship, MaxRelationship)
    rel_LastInteractionTime = Utility.GetCurrentRealTime()
    rel_InteractionCount += 1
    
    if rel_Strength > 50.0
        rel_bIsFriend = True
        rel_bIsRival = False
    ElseIf rel_Strength < -30.0
        rel_bIsFriend = False
        rel_bIsRival = True
    EndIf
    
    if rel_InteractionCount > 20 && rel_Familiarity < 100.0
        rel_Familiarity = Math.Min(rel_Familiarity + 2.0, 100.0)
    EndIf
    
    Relationships[idx] = rel
    
    RealisticAI_DebugLogger.Log("Relationship: " + actorA.GetName() + " <-> " + actorB.GetName() + " changed by " + delta + " (now: " + rel_Strength + ")")
EndFunction

Function DoFavor(Actor actorA, Actor actorB)
    ModifyRelationship(actorA, actorB, GainPerFavor)
EndFunction

Function DoHostileAction(Actor actorA, Actor actorB)
    ModifyRelationship(actorA, actorB, LossPerHostile)
EndFunction

Function ApplyRelationshipDecay(Actor actor)
    Float currentTime = Utility.GetCurrentRealTime()
    Int i = 0
    while i < Relationships.Length
        RelationshipData rel = Relationships[i]
        if rel_ActorA == actor || rel_ActorB == actor
            Float timeSinceLastInteraction = currentTime - rel_LastInteractionTime
            if timeSinceLastInteraction > 86400.0
                Float decay = RelationshipDecayRate * (timeSinceLastInteraction / 3600.0)
                rel_Strength = ClampFloat(rel_Strength - decay, MinRelationship, MaxRelationship)
                Relationships[i] = rel
            EndIf
        EndIf
        i += 1
    EndWhile
EndFunction

Int Function FindRelationshipIndex(Actor actorA, Actor actorB) Global
    Int i = 0
    while i < Relationships.Length
        RelationshipData rel = Relationships[i]
        if (rel_ActorA == actorA && rel_ActorB == actorB) || (rel_ActorA == actorB && rel_ActorB == actorA)
            return i
        EndIf
        i += 1
    EndWhile
    return -1
EndFunction

Bool Function AreFriends(Actor actorA, Actor actorB) Global
    Int idx = FindRelationshipIndex(actorA, actorB)
    if idx >= 0
        return RelationshipData_bIsFriend[idx]
    EndIf
    return actorA.GetRelationshipRank(actorB) > 0
EndFunction

Bool Function AreRivals(Actor actorA, Actor actorB) Global
    Int idx = FindRelationshipIndex(actorA, actorB)
    if idx >= 0
        return RelationshipData_bIsRival[idx]
    EndIf
    return actorA.GetRelationshipRank(actorB) < 0
EndFunction

Float Function ClampFloat(Float val, Float min, Float max) Global
    if val < min
        return min
    ElseIf val > max
        return max
    EndIf
    return val
EndFunction

Event OnRelationshipChange(Actor actor, Actor target, Float change)
    ModifyRelationship(actor, target, change)
EndEvent
