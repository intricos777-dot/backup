Scriptname RealisticAI_DynamicRoutines extends Form

Actor[] ActorRoutine_ActorRef

RoutineAction[] ActorRoutine_DailyRoutine

Int[] ActorRoutine_CurrentActionIndex

Float[] ActorRoutine_RoutineAdherence

Bool[] ActorRoutine_bNeedsUpdate
Float BaseAdherence = 0.7
Float UpdateCheckInterval = 120.0

Function GenerateRoutine(Actor actor)
    Int idx = FindRoutine(actor)
    if idx >= 0
        Routines.Remove(idx)
    EndIf
    
    Actor routine_ActorRef
    
    Array<RoutineAction> routine_DailyRoutine
    
    Int routine_CurrentActionIndex
    
    Float routine_RoutineAdherence
    
    Bool routine_bNeedsUpdate
    routine_ActorRef = actor
    routine_CurrentActionIndex = -1
    routine_RoutineAdherence = BaseAdherence
    routine_bNeedsUpdate = True
    
    String wakeUp_ActionName
    
    Float wakeUp_TimeOfDay
    
    Float wakeUp_Duration
    
    String wakeUp_LocationName
    
    Float wakeUp_Priority
    
    Bool wakeUp_bIsFlexible
    
    Float wakeUp_FlexibilityWindow
    wakeUp_ActionName = "WakeUp"
    wakeUp_TimeOfDay = 6.0
    wakeUp_Duration = 0.5
    wakeUp_Priority = 100.0
    routine_DailyRoutine.Add(wakeUp)
    
    String morningMeal_ActionName
    
    Float morningMeal_TimeOfDay
    
    Float morningMeal_Duration
    
    String morningMeal_LocationName
    
    Float morningMeal_Priority
    
    Bool morningMeal_bIsFlexible
    
    Float morningMeal_FlexibilityWindow
    morningMeal_ActionName = "MorningMeal"
    morningMeal_TimeOfDay = 7.0
    morningMeal_Duration = 1.0
    morningMeal_Priority = 90.0
    morningMeal_bIsFlexible = True
    morningMeal_FlexibilityWindow = 1.0
    routine_DailyRoutine.Add(morningMeal)
    
    String work_ActionName
    
    Float work_TimeOfDay
    
    Float work_Duration
    
    String work_LocationName
    
    Float work_Priority
    
    Bool work_bIsFlexible
    
    Float work_FlexibilityWindow
    work_ActionName = "Work"
    work_TimeOfDay = 8.0
    work_Duration = 4.0
    work_Priority = 80.0
    work_bIsFlexible = True
    work_FlexibilityWindow = 1.0
    routine_DailyRoutine.Add(work)
    
    String middayMeal_ActionName
    
    Float middayMeal_TimeOfDay
    
    Float middayMeal_Duration
    
    String middayMeal_LocationName
    
    Float middayMeal_Priority
    
    Bool middayMeal_bIsFlexible
    
    Float middayMeal_FlexibilityWindow
    middayMeal_ActionName = "MiddayMeal"
    middayMeal_TimeOfDay = 12.0
    middayMeal_Duration = 1.0
    middayMeal_Priority = 85.0
    routine_DailyRoutine.Add(middayMeal)
    
    String afternoonWork_ActionName
    
    Float afternoonWork_TimeOfDay
    
    Float afternoonWork_Duration
    
    String afternoonWork_LocationName
    
    Float afternoonWork_Priority
    
    Bool afternoonWork_bIsFlexible
    
    Float afternoonWork_FlexibilityWindow
    afternoonWork_ActionName = "AfternoonWork"
    afternoonWork_TimeOfDay = 13.0
    afternoonWork_Duration = 4.0
    afternoonWork_Priority = 75.0
    afternoonWork_bIsFlexible = True
    afternoonWork_FlexibilityWindow = 1.0
    routine_DailyRoutine.Add(afternoonWork)
    
    String eveningSocial_ActionName
    
    Float eveningSocial_TimeOfDay
    
    Float eveningSocial_Duration
    
    String eveningSocial_LocationName
    
    Float eveningSocial_Priority
    
    Bool eveningSocial_bIsFlexible
    
    Float eveningSocial_FlexibilityWindow
    eveningSocial_ActionName = "EveningSocial"
    eveningSocial_TimeOfDay = 18.0
    eveningSocial_Duration = 2.0
    eveningSocial_Priority = 60.0
    eveningSocial_bIsFlexible = True
    eveningSocial_FlexibilityWindow = 2.0
    routine_DailyRoutine.Add(eveningSocial)
    
    String sleep_ActionName
    
    Float sleep_TimeOfDay
    
    Float sleep_Duration
    
    String sleep_LocationName
    
    Float sleep_Priority
    
    Bool sleep_bIsFlexible
    
    Float sleep_FlexibilityWindow
    sleep_ActionName = "Sleep"
    sleep_TimeOfDay = 22.0
    sleep_Duration = 8.0
    sleep_Priority = 100.0
    routine_DailyRoutine.Add(sleep)
    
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
    while i < routine_DailyRoutine.Length
        RoutineAction action = routine_DailyRoutine[i]
        Float actionTime = action_TimeOfDay
        
        if action_bIsFlexible
            if currentHour >= actionTime - action_FlexibilityWindow && currentHour < actionTime + action_Duration + action_FlexibilityWindow
                Float score = action_Priority / (1.0 + Math.Abs(currentHour - actionTime))
                if score > bestPriority
                    bestPriority = score
                    bestActionIdx = i
                EndIf
            EndIf
        Else
            if currentHour >= actionTime && currentHour < actionTime + action_Duration
                if action_Priority > bestPriority
                    bestPriority = action_Priority
                    bestActionIdx = i
                EndIf
            EndIf
        EndIf
        i += 1
    EndWhile
    
    if bestActionIdx >= 0 && bestActionIdx != routine_CurrentActionIndex
        routine_CurrentActionIndex = bestActionIdx
        RealisticAI_DebugLogger.Log("DynamicRoutines: " + actor.GetName() + " starting routine: " + routine.RoutineAction_ActionName[bestActionIdx])
    EndIf
    
    Routines[idx] = routine
EndFunction

String Function GetCurrentRoutine(Actor actor) Global
    Int idx = FindRoutine(actor)
    if idx >= 0 && ActorRoutine_CurrentActionIndex[idx] >= 0
        return ActorRoutine_DailyRoutine[idx][ActorRoutine_CurrentActionIndex[idx]].ActionName
    EndIf
    return "Idle"
EndFunction

Int Function FindRoutine(Actor actor) Global
    Int i = 0
    while i < Routines.Length
        if ActorRoutine_ActorRef[i] == actor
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
