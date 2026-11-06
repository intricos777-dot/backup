Scriptname RealisticAI_CombatStyleManager extends Form

import DebugLogger
import MathUtils
import ArrayUtils

Config RealisticAI_CombatConfig

CombatStyleManager Property Instance Auto Hidden

Actor Property PlayerRef Auto

Float FlankDistance = 300.0
Float RetreatHealthThreshold = 0.3
Float GroupCoordinationRadius = 500.0
Int MaxFlankers = 2
Bool bUseCover = True
Bool bDynamicTactics = True

Struct CombatTactic
    String Name
    Float Weight
    Float HealthThreshold
    Float DistanceThreshold
    Bool RequiresAllies
EndStruct

Array<CombatTactic> Tactics
Int CurrentTacticIndex = -1

Function CombatStyleManager GetInstance() Global
    if Instance == None
        Instance = CombatStyleManager.CreateInstance()
    EndIf
    return Instance
EndFunction

Function InitializeActor(Actor actor)
    if actor == None || !actor.IsValid()
        return
    EndIf
    
    SetupCombatStyle(actor)
    SetupCombatOverrides(actor)
EndFunction

Function SetupCombatStyle(Actor actor)
    ActorBase base = actor.GetActorBase()
    if base == None
        return
    EndIf
    
    CombatStyle style = base.GetCombatStyle()
    if style == None
        return
    EndIf
    
    style.SetMeleeBlockChance(GetConfigValue("BlockChance", 40))
    style.SetMeleeAttackChance(GetConfigValue("AttackChance", 70))
    style.SetMeleePowerAttackChance(GetConfigValue("PowerAttackChance", 25))
    style.SetMeleeBashChance(GetConfigValue("BashChance", 15))
    style.SetRangedAttackChance(GetConfigValue("RangedAttackChance", 60))
    style.SetRangedPowerAttackChance(GetConfigValue("RangedPowerAttackChance", 20))
    style.SetFleeChance(GetConfigValue("FleeChance", 10))
    style.SetDodgeChance(GetConfigValue("DodgeChance", 20))
    style.SetAllowBashWhileAttacking(GetConfigValue("AllowBashWhileAttacking", True))
    style.SetAllowPowerAttackWhileAttacking(GetConfigValue("AllowPowerAttackWhileAttacking", True))
EndFunction

Function SetupCombatOverrides(Actor actor)
    actor.SetAV("Aggression", GetConfigValue("Aggression", 50))
    actor.SetAV("Confidence", GetConfigValue("Confidence", 50))
    actor.SetAV("Morality", GetConfigValue("Morality", 0))
    actor.SetAV("Assistance", GetConfigValue("Assistance", 50))
EndFunction

Function UpdateCombatAI(Actor actor)
    if actor == None || !actor.IsValid() || actor.IsDead() || !actor.IsInCombat()
        return
    EndIf
    
    Actor target = actor.GetCombatTarget()
    if target == None
        return
    EndIf
    
    Float healthRatio = actor.GetHealth() / actor.GetMaxHealth()
    Float distance = actor.GetDistance(target)
    
    SelectTactic(actor, target, healthRatio, distance)
    ExecuteTactic(actor, target, healthRatio, distance)
    CoordinateWithAllies(actor, target)
EndFunction

Function SelectTactic(Actor actor, Actor target, Float healthRatio, Float distance)
    Float bestScore = -1.0
    Int bestIndex = -1
    
    Int i = 0
    while i < Tactics.Length
        CombatTactic tactic = Tactics[i]
        
        if healthRatio < tactic.HealthThreshold
            i += 1
            continue
        EndIf
        
        if distance > tactic.DistanceThreshold
            i += 1
            continue
        EndIf
        
        if tactic.RequiresAllies && !HasNearbyAllies(actor)
            i += 1
            continue
        EndIf
        
        Float score = tactic.Weight * MathUtils.RandomFloat(0.8, 1.2)
        if score > bestScore
            bestScore = score
            bestIndex = i
        EndIf
        
        i += 1
    EndWhile
    
    if bestIndex >= 0 && bestIndex != CurrentTacticIndex
        CurrentTacticIndex = bestIndex
        DebugLogger.Log("RealisticAI: " + actor.GetName() + " selected tactic: " + Tactics[bestIndex].Name)
    EndIf
EndFunction

Function ExecuteTactic(Actor actor, Actor target, Float healthRatio, Float distance)
    if CurrentTacticIndex < 0
        return
    EndIf
    
    CombatTactic tactic = Tactics[CurrentTacticIndex]
    
    if tactic.Name == "Flank"
        ExecuteFlank(actor, target)
    ElseIf tactic.Name == "Retreat"
        ExecuteRetreat(actor, target)
    ElseIf tactic.Name == "Aggressive"
        ExecuteAggressive(actor, target)
    ElseIf tactic.Name == "Defensive"
        ExecuteDefensive(actor, target)
    ElseIf tactic.Name == "Ranged"
        ExecuteRanged(actor, target)
    ElseIf tactic.Name == "GroupAssault"
        ExecuteGroupAssault(actor, target)
    EndIf
EndFunction

Function ExecuteFlank(Actor actor, Actor target)
    if !bUseCover
        return
    EndIf
    
    ObjectReference cover = FindCoverPosition(actor, target, FlankDistance)
    if cover != None
        actor.MoveTo(cover)
    EndIf
EndFunction

Function ExecuteRetreat(Actor actor, Actor target)
    Vector3 retreatPos = MathUtils.GetFleePosition(actor, target, 500.0)
    actor.MoveTo(retreatPos)
    
    if actor.GetEquippedWeapon() != None
        actor.UnequipItem(actor.GetEquippedWeapon())
    EndIf
EndFunction

Function ExecuteAggressive(Actor actor, Actor target)
    actor.SetAV("Aggression", 100)
    actor.SetAV("Confidence", 100)
EndFunction

Function ExecuteDefensive(Actor actor, Actor target)
    actor.SetAV("Aggression", 30)
    actor.SetAV("Confidence", 70)
    actor.SetAV("BlockChance", 80)
EndFunction

Function ExecuteRanged(Actor actor, Actor target)
    Float distance = actor.GetDistance(target)
    if distance < 1000.0
        Vector3 retreatPos = MathUtils.GetFleePosition(actor, target, 1500.0)
        actor.MoveTo(retreatPos)
    EndIf
EndFunction

Function ExecuteGroupAssault(Actor actor, Actor target)
    Array<Actor> allies = GetNearbyAllies(actor, GroupCoordinationRadius)
    Int i = 0
    while i < allies.Length
        Actor ally = allies[i]
        if ally != actor && ally.IsValid() && !ally.IsDead() && ally.GetCombatTarget() != target
            ally.SetCombatTarget(target)
        EndIf
        i += 1
    EndWhile
EndFunction

Function CoordinateWithAllies(Actor actor, Actor target)
    if !bDynamicTactics
        return
    EndIf
    
    Array<Actor> allies = GetNearbyAllies(actor, GroupCoordinationRadius)
    if allies.Length < 2
        return
    EndIf
    
    Int flankers = 0
    Int i = 0
    while i < allies.Length && flankers < MaxFlankers
        Actor ally = allies[i]
        if ally != actor && ally.IsValid() && !ally.IsDead()
            Float allyDist = ally.GetDistance(target)
            if allyDist > FlankDistance * 0.5 && allyDist < FlankDistance * 1.5
                ObjectReference cover = FindCoverPosition(ally, target, FlankDistance)
                if cover != None
                    ally.MoveTo(cover)
                    flankers += 1
                EndIf
            EndIf
        EndIf
        i += 1
    EndWhile
EndFunction

Function FindCoverPosition(Actor actor, Actor target, Float radius) Native

Function HasNearbyAllies(Actor actor) Global
    Array<Actor> allies = GetNearbyAllies(actor, GroupCoordinationRadius)
    return allies.Length > 1
EndFunction

Function GetNearbyAllies(Actor actor, Float radius) Global
    Array<Actor> result = new Array<Actor>()
    Actor[] nearby = actor.GetActorsInRadius(radius)
    
    Int i = 0
    while i < nearby.Length
        Actor other = nearby[i]
        if other != actor && other.IsValid() && !other.IsDead() && other.GetFactionRank(actor.GetFaction()) >= 0
            result.Add(other)
        EndIf
        i += 1
    EndWhile
    
    return result
EndFunction

Event OnCombatStart(Actor actor, Actor target)
    DebugLogger.Log("RealisticAI: Combat started - " + actor.GetName() + " vs " + target.GetName())
    CurrentTacticIndex = -1
EndEvent

Event OnCombatEnd(Actor actor)
    DebugLogger.Log("RealisticAI: Combat ended - " + actor.GetName())
    CurrentTacticIndex = -1
    actor.SetAV("Aggression", GetConfigValue("Aggression", 50))
    actor.SetAV("Confidence", GetConfigValue("Confidence", 50))
EndEvent

Function GetConfigValue(String key, Var defaultValue) Global
    ; Implementation reads from RealisticAI_Config.ini
    return defaultValue
EndFunction