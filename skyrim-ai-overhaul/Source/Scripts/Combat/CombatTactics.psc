Scriptname RealisticAI_CombatTactics extends Form

import DebugLogger
import MathUtils

Struct TacticDefinition
    String Name
    Float Weight
    Float MinHealth
    Float MaxDistance
    Float MinDistance
    Int MinAllies
    Bool bRequiresRanged
    Bool bRequiresCover
    Bool bIsAggressive
    Bool bIsDefensive
EndStruct

Array<TacticDefinition> Tactics
Int CurrentTacticIndex = -1

Function Initialize()
    TacticDefinition flank
    flank.Name = "Flank"
    flank.Weight = 50.0
    flank.MinHealth = 0.3
    flank.MaxDistance = 1000.0
    flank.MinDistance = 100.0
    flank.MinAllies = 1
    flank.bIsAggressive = True
    Tactics.Add(flank)
    
    TacticDefinition rush
    rush.Name = "Rush"
    rush.Weight = 70.0
    rush.MinHealth = 0.5
    rush.MaxDistance = 500.0
    rush.MinAllies = 0
    rush.bIsAggressive = True
    Tactics.Add(rush)
    
    TacticDefinition defensive
    defensive.Name = "Defensive"
    defensive.Weight = 40.0
    defensive.MinHealth = 0.0
    defensive.MaxDistance = 2000.0
    defensive.MinDistance = 200.0
    defensive.bIsDefensive = True
    Tactics.Add(defensive)
    
    TacticDefinition ranged
    ranged.Name = "Ranged"
    ranged.Weight = 60.0
    ranged.MinHealth = 0.2
    ranged.MaxDistance = 3000.0
    ranged.MinDistance = 500.0
    ranged.bRequiresRanged = True
    Tactics.Add(ranged)
    
    TacticDefinition retreat
    retreat.Name = "Retreat"
    retreat.Weight = 80.0
    retreat.MinHealth = 0.0
    retreat.MaxHealth = 0.35
    retreat.MaxDistance = 5000.0
    retreat.MinAllies = 0
    retreat.bIsDefensive = True
    Tactics.Add(retreat)
    
    TacticDefinition groupAssault
    groupAssault.Name = "GroupAssault"
    groupAssault.Weight = 90.0
    groupAssault.MinHealth = 0.4
    groupAssault.MaxDistance = 800.0
    groupAssault.MinAllies = 2
    groupAssault.bIsAggressive = True
    Tactics.Add(groupAssault)
EndFunction

Int Function SelectTactic(Actor actor, Actor target, Float healthRatio, Float distance)
    Float bestScore = -1.0
    Int bestIdx = -1
    
    Int i = 0
    while i < Tactics.Length
        TacticDefinition t = Tactics[i]
        
        if healthRatio < t.MinHealth
            i += 1
            continue
        EndIf
        if healthRatio > t.MaxHealth
            i += 1
            continue
        EndIf
        if distance > t.MaxDistance || distance < t.MinDistance
            i += 1
            continue
        EndIf
        if t.MinAllies > 0 && CountNearbyAllies(actor, 800.0) < t.MinAllies
            i += 1
            continue
        EndIf
        
        Float score = t.Weight * Utility.RandomFloat(0.7, 1.3)
        if score > bestScore
            bestScore = score
            bestIdx = i
        EndIf
        i += 1
    EndWhile
    
    if bestIdx >= 0
        CurrentTacticIndex = bestIdx
        DebugLogger.Log("CombatTactics: Selected " + Tactics[bestIdx].Name + " for " + actor.GetName())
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
        return Tactics[CurrentTacticIndex].Name
    EndIf
    return "None"
EndFunction
