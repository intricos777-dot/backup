Scriptname RealisticAI_DynamicRoutines extends Form

import DebugLogger
import MathUtils

Struct RoutineAction
    String ActionName
    Float TimeOfDay
    Float Duration
    String LocationName
    Float Priority
    Bool bIsFlexible
    Float FlexibilityWindow
EndStruct

Struct ActorRoutine
    Actor ActorRef
    Array<RoutineAction> DailyRoutine
    Int CurrentActionIndex
    Float RoutineAdherence
    Bool bNeedsUpdate
EndStruct

Array<ActorRoutine> Routines
Float BaseAdherence = 0.7
Float UpdateCheckInterval = 120.0

Function GenerateRoutine(Actor actor)
    Int idx = FindRoutine(actor)
    if idx >= 0
        Routines.Remove(idx)
    EndIf
    
    ActorRoutine routine
    routine.ActorRef = actor
    routine.CurrentActionIndex = -1
    routine.RoutineAdherence = BaseAdherence
    routine.bNeedsUpdate = True
    
    RoutineAction wakeUp
    wakeUp.ActionName = "WakeUp"
    wakeUp.TimeOfDay = 6.0
    wakeUp.Duration = 0.5
    wakeUp.Priority = 100.0
    routine.DailyRoutine.Add(wakeUp)
    
    RoutineAction morningMeal
    morningMeal.ActionName = "MorningMeal"
    morningMeal.TimeOfDay = 7.0
    morningMeal.Duration = 1.0
    morningMeal.Priority = 90.0
    morningMeal.bIsFlexible = True
    morningMeal.FlexibilityWindow = 1.0
    routine.DailyRoutine.Add(morningMeal)
    
    RoutineAction work
    work.ActionName = "Work"
    work.TimeOfDay = 8.0
    work.Duration = 4.0
    work.Priority = 80.0
    work.bIsFlexible = True
    work.FlexibilityWindow = 1.0
    routine.DailyRoutine.Add(work)
    
    RoutineAction middayMeal
    middayMeal.ActionName = "MiddayMeal"
    middayMeal.TimeOfDay = 12.0
    middayMeal.Duration = 1.0
    middayMeal.Priority = 85.0
    routine.DailyRoutine.Add(middayMeal)
    
    RoutineAction afternoonWork
    afternoonWork.ActionName = "AfternoonWork"
    afternoonWork.TimeOfDay = 13.0
    afternoonWork.Duration = 4.0
    afternoonWork.Priority = 75.0
    afternoonWork.bIsFlexible = True
    afternoonWork.FlexibilityWindow = 1.0
    routine.DailyRoutine.Add(afternoonWork)
    
    RoutineAction eveningSocial
    eveningSocial.ActionName = "EveningSocial"
    eveningSocial.TimeOfDay = 18.0
    eveningSocial.Duration = 2.0
    eveningSocial.Priority = 60.0
    eveningSocial.bIsFlexible = True
    eveningSocial.FlexibilityWindow = 2.0
    routine.DailyRoutine.Add(eveningSocial)
    
    RoutineAction sleep
    sleep.ActionName = "Sleep"
    sleep.TimeOfDay = 22.0
    sleep.Duration = 8.0
    sleep.Priority = 100.0
    routine.DailyRoutine.Add(sleep)
    
    Routines.Add(routine)
EndFunction

Function UpdateRoutine(Actor actor)
    Int idx = FindRoutine(actor)
    if idx < 0
        GenerateRoutine(actor)
        return
    EndIf
    
    ActorRoutine routine = Routines[idx]
    Float currentHour = GetCurrentHour()
    
    if actor.IsInCombat()
        Routines[idx] = routine
        return
    EndIf
    
    Int bestActionIdx = -1
    Float bestPriority = -1.0
    
    Int i = 0
    while i < routine.DailyRoutine.Length
        RoutineAction action = routine.DailyRoutine[i]
        Float actionTime = action.TimeOfDay
        
        if action.bIsFlexible
            if currentHour >= actionTime - action.FlexibilityWindow && currentHour < actionTime + action.Duration + action.FlexibilityWindow
                Float score = action.Priority / (1.0 + Math.Abs(currentHour - actionTime))
                if score > bestPriority
                    bestPriority = score
                    bestActionIdx = i
                EndIf
            EndIf
        Else
            if currentHour >= actionTime && currentHour < actionTime + action.Duration
                if action.Priority > bestPriority
                    bestPriority = action.Priority
                    bestActionIdx = i
                EndIf
            EndIf
        EndIf
        i += 1
    EndWhile
    
    if bestActionIdx >= 0 && bestActionIdx != routine.CurrentActionIndex
        routine.CurrentActionIndex = bestActionIdx
        DebugLogger.Log("DynamicRoutines: " + actor.GetName() + " starting routine: " + routine.DailyRoutine[bestActionIdx].ActionName)
    EndIf
    
    Routines[idx] = routine
EndFunction

String Function GetCurrentRoutine(Actor actor) Global
    Int idx = FindRoutine(actor)
    if idx >= 0 && Routines[idx].CurrentActionIndex >= 0
        return Routines[idx].DailyRoutine[Routines[idx].CurrentActionIndex].ActionName
    EndIf
    return "Idle"
EndFunction

Int Function FindRoutine(Actor actor) Global
    Int i = 0
    while i < Routines.Length
        if Routines[i].ActorRef == actor
            return i
        EndIf
        i += 1
    EndWhile
    return -1
EndFunction

Float Function GetCurrentHour() Global
    Float gameTime = Utility.GetCurrentGameTime()
    Float dayFraction = gameTime - Math.Floor(gameTime)
    return dayFraction * 24.0
EndFunction
