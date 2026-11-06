Scriptname RealisticAI_FactionDynamics extends Form

Faction[] FactionData_FactionRef

String[] FactionData_FactionName

Float[] FactionData_OverallStrength

Float[] FactionData_TerritoryInfluence

Float[] FactionData_EconomicPower

Float[] FactionData_MilitaryPower

Int[] FactionData_MemberCount

Bool[] FactionData_bIsPlayerFaction
Faction[] FactionRelationship_FactionA
Faction[] FactionRelationship_FactionB
Float[] FactionRelationship_Relationship
Float[] FactionRelationship_Trust
Float[] FactionRelationship_TradeAgreement
Bool[] FactionRelationship_bAtWar
Bool[] FactionRelationship_bAlliance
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
    
    Faction data_FactionRef
    
    String data_FactionName
    
    Float data_OverallStrength
    
    Float data_TerritoryInfluence
    
    Float data_EconomicPower
    
    Float data_MilitaryPower
    
    Int data_MemberCount
    
    Bool data_bIsPlayerFaction
    data_FactionRef = faction
    data_FactionName = faction.GetName()
    data_OverallStrength = 50.0
    data_TerritoryInfluence = 50.0
    data_EconomicPower = 50.0
    data_MilitaryPower = 50.0
    data_MemberCount = CountFactionMembers(faction)
    data_bIsPlayerFaction = False
    Factions.Add(data)
    
    RealisticAI_DebugLogger.Log("FactionDynamics: Registered faction " + faction.GetName())
EndFunction

Function SetFactionStrength(Faction faction, Float strength)
    Int idx = FindFactionIndex(faction)
    if idx >= 0
        FactionData data = Factions[idx]
        data_OverallStrength = Math.Clamp(strength, 0.0, 100.0)
        Factions[idx] = data
    EndIf
EndFunction

Function ModifyFactionRelationship(Faction factionA, Faction factionB, Float delta)
    if factionA == None || factionB == None || factionA == factionB
        return
    EndIf
    
    Int idx = FindRelationshipIndex(factionA, factionB)
    
    if idx < 0
        Faction rel_FactionA
        Faction rel_FactionB
        Float rel_Relationship
        Float rel_Trust
        Float rel_TradeAgreement
        Bool rel_bAtWar
        Bool rel_bAlliance
        rel_FactionA = factionA
        rel_FactionB = factionB
        rel_Relationship = GetDefaultFactionRelationship(factionA, factionB)
        rel_Trust = 0.0
        rel_TradeAgreement = 0.0
        rel_bAtWar = False
        rel_bAlliance = False
        idx = FactionRelations.Length
        FactionRelations.Add(rel)
    EndIf
    
    FactionRelationship rel = FactionRelations[idx]
    rel_Relationship = Math.Clamp(rel_Relationship + delta, -100.0, 100.0)
    
    if rel_Relationship < WarThreshold
        rel_bAtWar = True
        rel_bAlliance = False
    ElseIf rel_Relationship > AllianceThreshold
        rel_bAtWar = False
        rel_bAlliance = True
    Else
        rel_bAtWar = False
        rel_bAlliance = False
    EndIf
    
    FactionRelations[idx] = rel
    
    RealisticAI_DebugLogger.Log("FactionDynamics: " + factionA.GetName() + " <-> " + factionB.GetName() + " relationship: " + rel_Relationship)
EndFunction

Float Function GetDefaultFactionRelationship(Faction factionA, Faction factionB) Global
    return factionA.GetReaction(factionB) * 20.0
EndFunction

Float Function GetFactionRelationship(Faction factionA, Faction factionB) Global
    Int idx = FindRelationshipIndex(factionA, factionB)
    if idx >= 0
        return FactionRelationship_Relationship[idx]
    EndIf
    return GetDefaultFactionRelationship(factionA, factionB)
EndFunction

Bool Function AreFactionsAtWar(Faction factionA, Faction factionB) Global
    Int idx = FindRelationshipIndex(factionA, factionB)
    if idx >= 0
        return FactionRelationship_bAtWar[idx]
    EndIf
    return factionA.GetReaction(factionB) < 0
EndFunction

Bool Function AreFactionsAllied(Faction factionA, Faction factionB) Global
    Int idx = FindRelationshipIndex(factionA, factionB)
    if idx >= 0
        return FactionRelationship_bAlliance[idx]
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
        if FactionData_FactionRef[i] == faction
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
        if (rel_FactionA == factionA && rel_FactionB == factionB) || (rel_FactionA == factionB && rel_FactionB == factionA)
            return i
        EndIf
        i += 1
    EndWhile
    return -1
EndFunction
