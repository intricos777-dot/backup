Scriptname RealisticAI_FactionDynamics extends Form

import DebugLogger
import MathUtils

Struct FactionData
    Faction FactionRef
    String FactionName
    Float OverallStrength
    Float TerritoryInfluence
    Float EconomicPower
    Float MilitaryPower
    Int MemberCount
    Bool bIsPlayerFaction
EndStruct

Struct FactionRelationship
    Faction FactionA
    Faction FactionB
    Float Relationship
    Float Trust
    Float TradeAgreement
    Bool bAtWar
    Bool bAlliance
EndStruct

Array<FactionData> Factions
Array<FactionRelationship> FactionRelations
Float RelationshipChangeRate = 0.5
Float WarThreshold = -60.0
Float AllianceThreshold = 60.0

Function RegisterFaction(Faction faction)
    if faction == None
        return
    EndIf
    
    if FindFactionIndex(faction) >= 0
        return
    EndIf
    
    FactionData data
    data.FactionRef = faction
    data.FactionName = faction.GetName()
    data.OverallStrength = 50.0
    data.TerritoryInfluence = 50.0
    data.EconomicPower = 50.0
    data.MilitaryPower = 50.0
    data.MemberCount = CountFactionMembers(faction)
    data.bIsPlayerFaction = False
    Factions.Add(data)
    
    DebugLogger.Log("FactionDynamics: Registered faction " + faction.GetName())
EndFunction

Function SetFactionStrength(Faction faction, Float strength)
    Int idx = FindFactionIndex(faction)
    if idx >= 0
        FactionData data = Factions[idx]
        data.OverallStrength = Math.Clamp(strength, 0.0, 100.0)
        Factions[idx] = data
    EndIf
EndFunction

Function ModifyFactionRelationship(Faction factionA, Faction factionB, Float delta)
    if factionA == None || factionB == None || factionA == factionB
        return
    EndIf
    
    Int idx = FindRelationshipIndex(factionA, factionB)
    
    if idx < 0
        FactionRelationship rel
        rel.FactionA = factionA
        rel.FactionB = factionB
        rel.Relationship = GetDefaultFactionRelationship(factionA, factionB)
        rel.Trust = 0.0
        rel.TradeAgreement = 0.0
        rel.bAtWar = False
        rel.bAlliance = False
        idx = FactionRelations.Length
        FactionRelations.Add(rel)
    EndIf
    
    FactionRelationship rel = FactionRelations[idx]
    rel.Relationship = Math.Clamp(rel.Relationship + delta, -100.0, 100.0)
    
    if rel.Relationship < WarThreshold
        rel.bAtWar = True
        rel.bAlliance = False
    ElseIf rel.Relationship > AllianceThreshold
        rel.bAtWar = False
        rel.bAlliance = True
    Else
        rel.bAtWar = False
        rel.bAlliance = False
    EndIf
    
    FactionRelations[idx] = rel
    
    DebugLogger.Log("FactionDynamics: " + factionA.GetName() + " <-> " + factionB.GetName() + " relationship: " + rel.Relationship)
EndFunction

Float Function GetDefaultFactionRelationship(Faction factionA, Faction factionB) Global
    return factionA.GetReaction(factionB) * 20.0
EndFunction

Float Function GetFactionRelationship(Faction factionA, Faction factionB) Global
    Int idx = FindRelationshipIndex(factionA, factionB)
    if idx >= 0
        return FactionRelations[idx].Relationship
    EndIf
    return GetDefaultFactionRelationship(factionA, factionB)
EndFunction

Bool Function AreFactionsAtWar(Faction factionA, Faction factionB) Global
    Int idx = FindRelationshipIndex(factionA, factionB)
    if idx >= 0
        return FactionRelations[idx].bAtWar
    EndIf
    return factionA.GetReaction(factionB) < 0
EndFunction

Bool Function AreFactionsAllied(Faction factionA, Faction factionB) Global
    Int idx = FindRelationshipIndex(factionA, factionB)
    if idx >= 0
        return FactionRelations[idx].bAlliance
    EndIf
    return factionA.GetReaction(factionB) > 0
EndFunction

Int Function CountFactionMembers(Faction faction) Global
    Int count = 0
    return count
EndFunction

Int Function FindFactionIndex(Faction faction) Global
    Int i = 0
    while i < Factions.Length
        if Factions[i].FactionRef == faction
            return i
        EndIf
        i += 1
    EndWhile
    return -1
EndFunction

Int Function FindRelationshipIndex(Faction factionA, Faction factionB) Global
    Int i = 0
    while i < FactionRelations.Length
        FactionRelationship rel = FactionRelations[i]
        if (rel.FactionA == factionA && rel.FactionB == factionB) || (rel.FactionA == factionB && rel.FactionB == factionA)
            return i
        EndIf
        i += 1
    EndWhile
    return -1
EndFunction
