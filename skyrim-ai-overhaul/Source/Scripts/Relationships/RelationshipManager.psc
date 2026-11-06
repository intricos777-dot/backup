Scriptname RealisticAI_RelationshipManager extends Form

import DebugLogger
import MathUtils

RelationshipManager Property Instance Auto Hidden

Struct RelationshipData
    Actor ActorA
    Actor ActorB
    Float Strength
    Float Trust
    Float Respect
    Float Familiarity
    Float LastInteractionTime
    Int InteractionCount
    Bool bIsFriend
    Bool bIsRival
    Bool bIsFamily
EndStruct

Array<RelationshipData> Relationships
Float RelationshipDecayRate = 0.001
Float MaxRelationship = 100.0
Float MinRelationship = -100.0
Float GainPerFavor = 5.0
Float LossPerHostile = -10.0

Function RelationshipManager GetInstance() Global
    if Instance == None
        Instance = RelationshipManager.CreateInstance()
    EndIf
    return Instance
EndFunction

Function InitializeActor(Actor actor)
    if actor == None || !actor.IsValid()
        return
    EndIf
    DebugLogger.Log("RelationshipManager: Initialized tracking for " + actor.GetName())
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
        return Relationships[idx].Strength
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
        RelationshipData rel
        rel.ActorA = actorA
        rel.ActorB = actorB
        rel.Strength = GetDefaultRelationship(actorA, actorB)
        rel.Trust = 0.0
        rel.Respect = 0.0
        rel.Familiarity = 0.0
        rel.LastInteractionTime = Utility.GetCurrentRealTime()
        rel.InteractionCount = 0
        rel.bIsFriend = False
        rel.bIsRival = False
        rel.bIsFamily = False
        idx = Relationships.Length
        Relationships.Add(rel)
    EndIf
    
    RelationshipData rel = Relationships[idx]
    rel.Strength = ClampFloat(rel.Strength + delta, MinRelationship, MaxRelationship)
    rel.LastInteractionTime = Utility.GetCurrentRealTime()
    rel.InteractionCount += 1
    
    if rel.Strength > 50.0
        rel.bIsFriend = True
        rel.bIsRival = False
    ElseIf rel.Strength < -30.0
        rel.bIsFriend = False
        rel.bIsRival = True
    EndIf
    
    if rel.InteractionCount > 20 && rel.Familiarity < 100.0
        rel.Familiarity = Math.Min(rel.Familiarity + 2.0, 100.0)
    EndIf
    
    Relationships[idx] = rel
    
    DebugLogger.Log("Relationship: " + actorA.GetName() + " <-> " + actorB.GetName() + " changed by " + delta + " (now: " + rel.Strength + ")")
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
        if rel.ActorA == actor || rel.ActorB == actor
            Float timeSinceLastInteraction = currentTime - rel.LastInteractionTime
            if timeSinceLastInteraction > 86400.0
                Float decay = RelationshipDecayRate * (timeSinceLastInteraction / 3600.0)
                rel.Strength = ClampFloat(rel.Strength - decay, MinRelationship, MaxRelationship)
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
        if (rel.ActorA == actorA && rel.ActorB == actorB) || (rel.ActorA == actorB && rel.ActorB == actorA)
            return i
        EndIf
        i += 1
    EndWhile
    return -1
EndFunction

Bool Function AreFriends(Actor actorA, Actor actorB) Global
    Int idx = FindRelationshipIndex(actorA, actorB)
    if idx >= 0
        return Relationships[idx].bIsFriend
    EndIf
    return actorA.GetRelationshipRank(actorB) > 0
EndFunction

Bool Function AreRivals(Actor actorA, Actor actorB) Global
    Int idx = FindRelationshipIndex(actorA, actorB)
    if idx >= 0
        return Relationships[idx].bIsRival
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
