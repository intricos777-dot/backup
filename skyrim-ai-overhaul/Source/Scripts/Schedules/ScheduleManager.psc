Scriptname RealisticAI_ScheduleManager extends Form

import DebugLogger
import MathUtils

ScheduleManager Property Instance Auto Hidden

Struct ScheduledActivity
    Int HourStart
    Int HourEnd
    String ActivityName
    Float Priority
    String Location
    Bool bIsSleeping
    Bool bIsEating
    Bool bIsWorking
EndStruct

Struct ActorSchedule
    Actor ActorRef
    Array<ScheduledActivity> Activities
    Int CurrentActivityIndex
    Float LastUpdateTime
EndStruct

Array<ActorSchedule> Schedules
Float UpdateInterval = 60.0
Bool bUseDynamicSchedules = True

Function ScheduleManager GetInstance() Global
    if Instance == None
        Instance = ScheduleManager.CreateInstance()
    EndIf
    return Instance
EndFunction

Function InitializeActor(Actor actor)
    if actor == None || !actor.IsValid()
        return
    EndIf
    
    ActorSchedule schedule
    schedule.ActorRef = actor
    schedule.CurrentActivityIndex = -1
    schedule.LastUpdateTime = 0.0
    
    GenerateDailySchedule(actor, schedule)
    Schedules.Add(schedule)
EndFunction

Function GenerateDailySchedule(Actor actor, ActorSchedule schedule)
    schedule.Activities = new Array<ScheduledActivity>
    
    ScheduledActivity sleep
    sleep.HourStart = 22
    sleep.HourEnd = 6
    sleep.ActivityName = "Sleeping"
    sleep.Priority = 100.0
    sleep.Location = "Bed"
    sleep.bIsSleeping = True
    schedule.Activities.Add(sleep)
    
    ScheduledActivity morning
    morning.HourStart = 6
    morning.HourEnd = 8
    morning.ActivityName = "MorningRoutine"
    morning.Priority = 80.0
    morning.bIsEating = True
    schedule.Activities.Add(morning)
    
    ScheduledActivity work
    work.HourStart = 8
    work.HourEnd = 12
    work.ActivityName = "Working"
    work.Priority = 90.0
    work.bIsWorking = True
    schedule.Activities.Add(work)
    
    ScheduledActivity lunch
    lunch.HourStart = 12
    lunch.HourEnd = 13
    lunch.ActivityName = "Lunch"
    lunch.Priority = 85.0
    lunch.bIsEating = True
    schedule.Activities.Add(lunch)
    
    ScheduledActivity afternoon
    afternoon.HourStart = 13
    afternoon.HourEnd = 17
    afternoon.ActivityName = "Working"
    afternoon.Priority = 90.0
    afternoon.bIsWorking = True
    schedule.Activities.Add(afternoon)
    
    ScheduledActivity evening
    evening.HourStart = 17
    evening.HourEnd = 19
    evening.ActivityName = "EveningSocial"
    evening.Priority = 60.0
    schedule.Activities.Add(evening)
    
    ScheduledActivity leisure
    leisure.HourStart = 19
    leisure.HourEnd = 22
    leisure.ActivityName = "Leisure"
    leisure.Priority = 50.0
    schedule.Activities.Add(leisure)
EndFunction

Function UpdateSchedule(Actor actor)
    if actor == None || !actor.IsValid()
        return
    EndIf
    
    Int scheduleIndex = FindScheduleIndex(actor)
    if scheduleIndex < 0
        return
    EndIf
    
    ActorSchedule schedule = Schedules[scheduleIndex]
    Float currentTime = Utility.GetCurrentRealTime()
    
    if currentTime - schedule.LastUpdateTime < UpdateInterval
        return
    EndIf
    schedule.LastUpdateTime = currentTime
    
    Int currentHour = GetCurrentHour()
    ScheduledActivity activity = FindActivityForHour(schedule.Activities, currentHour)
    
    if activity.ActivityName != ""
    {
        if schedule.CurrentActivityIndex < 0 || schedule.Activities[schedule.CurrentActivityIndex].ActivityName != activity.ActivityName
            ExecuteActivityTransition(actor, schedule, activity)
        EndIf
    }
    
    Schedules[scheduleIndex] = schedule
EndFunction

ScheduledActivity Function FindActivityForHour(Array<ScheduledActivity> activities, Int hour)
    Int i = 0
    while i < activities.Length
        ScheduledActivity act = activities[i]
        if act.HourStart <= act.HourEnd
            if hour >= act.HourStart && hour < act.HourEnd
                return act
            EndIf
        Else
            if hour >= act.HourStart || hour < act.HourEnd
                return act
            EndIf
        EndIf
        i += 1
    EndWhile
    
    ScheduledActivity idle
    idle.ActivityName = "Idle"
    idle.Priority = 10.0
    return idle
EndFunction

Function ExecuteActivityTransition(Actor actor, ActorSchedule schedule, ScheduledActivity activity)
    Int prevIndex = schedule.CurrentActivityIndex
    schedule.CurrentActivityIndex = -1
    
    Int i = 0
    while i < schedule.Activities.Length
        if schedule.Activities[i].ActivityName == activity.ActivityName
            schedule.CurrentActivityIndex = i
            i = schedule.Activities.Length
        EndIf
        i += 1
    EndWhile
    
    if prevIndex != schedule.CurrentActivityIndex
        DebugLogger.Log("Schedule: " + actor.GetName() + " transitioning to " + activity.ActivityName)
    EndIf
EndFunction

Int Function FindScheduleIndex(Actor actor)
    Int i = 0
    while i < Schedules.Length
        if Schedules[i].ActorRef == actor
            return i
        EndIf
        i += 1
    EndWhile
    return -1
EndFunction

Int Function GetCurrentHour() Global
    Float gameTime = Utility.GetCurrentGameTime()
    Float dayFraction = gameTime - Math.Floor(gameTime)
    return Math.Floor(dayFraction * 24.0)
EndFunction

String Function GetCurrentActivity(Actor actor) Global
    Int idx = FindScheduleIndex(actor)
    if idx >= 0 && Schedules[idx].CurrentActivityIndex >= 0
        return Schedules[idx].Activities[Schedules[idx].CurrentActivityIndex].ActivityName
    EndIf
    return "Unknown"
EndFunction

Function SetDynamicSchedules(Bool enabled)
    bUseDynamicSchedules = enabled
EndFunction
