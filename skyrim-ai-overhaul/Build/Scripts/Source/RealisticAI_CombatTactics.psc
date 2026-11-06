Scriptname RealisticAI_CombatTactics extends Form

String[] TacticDefinition_Name

Float[] TacticDefinition_Weight

Float[] TacticDefinition_MinHealth

Float[] TacticDefinition_MaxDistance

Float[] TacticDefinition_MinDistance

Int[] TacticDefinition_MinAllies

Bool[] TacticDefinition_bRequiresRanged

Bool[] TacticDefinition_bRequiresCover

Bool[] TacticDefinition_bIsAggressive

Bool[] TacticDefinition_bIsDefensive
Int CurrentTacticIndex = -1

Function Initialize()
    String flank_Name
    Float flank_Weight
    Float flank_MinHealth
    Float flank_MaxDistance
    Float flank_MinDistance
    Int flank_MinAllies
    Bool flank_bRequiresRanged
    Bool flank_bRequiresCover
    Bool flank_bIsAggressive
    Bool flank_bIsDefensive
    flank_Name = "Flank"
    flank_Weight = 50.0
    flank_MinHealth = 0.3
    flank_MaxDistance = 1000.0
    flank_MinDistance = 100.0
    flank_MinAllies = 1
    flank_bIsAggressive = True
    Tactics.Add(flank)
    
    String rush_Name
    
    Float rush_Weight
    
    Float rush_MinHealth
    
    Float rush_MaxDistance
    
    Float rush_MinDistance
    
    Int rush_MinAllies
    
    Bool rush_bRequiresRanged
    
    Bool rush_bRequiresCover
    
    Bool rush_bIsAggressive
    
    Bool rush_bIsDefensive
    rush_Name = "Rush"
    rush_Weight = 70.0
    rush_MinHealth = 0.5
    rush_MaxDistance = 500.0
    rush_MinAllies = 0
    rush_bIsAggressive = True
    Tactics.Add(rush)
    
    String defensive_Name
    
    Float defensive_Weight
    
    Float defensive_MinHealth
    
    Float defensive_MaxDistance
    
    Float defensive_MinDistance
    
    Int defensive_MinAllies
    
    Bool defensive_bRequiresRanged
    
    Bool defensive_bRequiresCover
    
    Bool defensive_bIsAggressive
    
    Bool defensive_bIsDefensive
    defensive_Name = "Defensive"
    defensive_Weight = 40.0
    defensive_MinHealth = 0.0
    defensive_MaxDistance = 2000.0
    defensive_MinDistance = 200.0
    defensive_bIsDefensive = True
    Tactics.Add(defensive)
    
    String ranged_Name
    
    Float ranged_Weight
    
    Float ranged_MinHealth
    
    Float ranged_MaxDistance
    
    Float ranged_MinDistance
    
    Int ranged_MinAllies
    
    Bool ranged_bRequiresRanged
    
    Bool ranged_bRequiresCover
    
    Bool ranged_bIsAggressive
    
    Bool ranged_bIsDefensive
    ranged_Name = "Ranged"
    ranged_Weight = 60.0
    ranged_MinHealth = 0.2
    ranged_MaxDistance = 3000.0
    ranged_MinDistance = 500.0
    ranged_bRequiresRanged = True
    Tactics.Add(ranged)
    
    String retreat_Name
    
    Float retreat_Weight
    
    Float retreat_MinHealth
    
    Float retreat_MaxDistance
    
    Float retreat_MinDistance
    
    Int retreat_MinAllies
    
    Bool retreat_bRequiresRanged
    
    Bool retreat_bRequiresCover
    
    Bool retreat_bIsAggressive
    
    Bool retreat_bIsDefensive
    retreat_Name = "Retreat"
    retreat_Weight = 80.0
    retreat_MinHealth = 0.0
    retreat.MaxHealth = 0.35
    retreat_MaxDistance = 5000.0
    retreat_MinAllies = 0
    retreat_bIsDefensive = True
    Tactics.Add(retreat)
    
    String groupAssault_Name
    
    Float groupAssault_Weight
    
    Float groupAssault_MinHealth
    
    Float groupAssault_MaxDistance
    
    Float groupAssault_MinDistance
    
    Int groupAssault_MinAllies
    
    Bool groupAssault_bRequiresRanged
    
    Bool groupAssault_bRequiresCover
    
    Bool groupAssault_bIsAggressive
    
    Bool groupAssault_bIsDefensive
    groupAssault_Name = "GroupAssault"
    groupAssault_Weight = 90.0
    groupAssault_MinHealth = 0.4
    groupAssault_MaxDistance = 800.0
    groupAssault_MinAllies = 2
    groupAssault_bIsAggressive = True
    Tactics.Add(groupAssault)
EndFunction

Int Function SelectTactic(Actor actor, Actor target, Float healthRatio, Float distance)
    Float bestScore = -1.0
    Int bestIdx = -1
    
    Int i = 0
    while i < Tactics.Length
        TacticDefinition t = Tactics[i]
        
        if healthRatio < t_MinHealth
            i += 1
            continue
        EndIf
        if healthRatio > t.MaxHealth
            i += 1
            continue
        EndIf
        if distance > t_MaxDistance || distance < t_MinDistance
            i += 1
            continue
        EndIf
        if t_MinAllies > 0 && CountNearbyAllies(actor, 800.0) < t_MinAllies
            i += 1
            continue
        EndIf
        
        Float score = t_Weight * Utility.RandomFloat(0.7, 1.3)
        if score > bestScore
            bestScore = score
            bestIdx = i
        EndIf
        i += 1
    EndWhile
    
    if bestIdx >= 0
        CurrentTacticIndex = bestIdx
        RealisticAI_DebugLogger.Log("CombatTactics: Selected " + TacticDefinition_Name[bestIdx] + " for " + actor.GetName())
    EndIf
    
    return bestIdx
EndFunction

Int Function CountNearbyAllies(Actor actor, Float radius) Global
    Actor[] nearby = actor.GetActorsInRadius(radius)
    Int count = 0
    Int i = 0
    while i < nearby.Length
        Actor other = nearby[i]
        if other != actor && other.IsValid() && !other.IsDead() && other.GetFactionRank(actor.GetFaction()) >= 0
            count += 1
        EndIf
        i += 1
    EndWhile
    return count
EndFunction

String Function GetCurrentTacticName() Global
    if CurrentTacticIndex >= 0 && CurrentTacticIndex < Tactics.Length
        return TacticDefinition_Name[CurrentTacticIndex]
    EndIf
    return "None"
EndFunction
