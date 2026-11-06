Scriptname RealisticAI_ScheduleManager extends Form

ScheduleManager Property Instance Auto Hidden

Actor[] ActorSchedule_ActorRef

ScheduledActivity[] ActorSchedule_Activities

Int[] ActorSchedule_CurrentActivityIndex

Float[] ActorSchedule_LastUpdateTime
Float UpdateInterval = 60.0
Bool bUseDynamicSchedules = True

ScheduleManager Function GetInstance() Global
    if Instance == None
        Instance = ScheduleManager.CreateInstance()
    EndIf
    return Instance
EndFunction

Function InitializeActor(Actor actor)
    if actor == None || !actor.IsValid()
        return
    EndIf
    
    Actor schedule_ActorRef
    
    Array<ScheduledActivity> schedule_Activities
    
    Int schedule_CurrentActivityIndex
    
    Float schedule_LastUpdateTime
    schedule_ActorRef = actor
    schedule_CurrentActivityIndex = -1
    schedule_LastUpdateTime = 0.0
    
    GenerateDailySchedule(actor, schedule)
    Schedules.Add(schedule)
EndFunction

Function GenerateDailySchedule(Actor actor, ActorSchedule schedule)
    schedule_Activities = new Form[128]
    
    Int sleep_HourStart
    
    Int sleep_HourEnd
    
    String sleep_ActivityName
    
    Float sleep_Priority
    
    String sleep_Location
    
    Bool sleep_bIsSleeping
    
    Bool sleep_bIsEating
    
    Bool sleep_bIsWorking
    sleep_HourStart = 22
    sleep_HourEnd = 6
    sleep_ActivityName = "Sleeping"
    sleep_Priority = 100.0
    sleep_Location = "Bed"
    sleep_bIsSleeping = True
    schedule_Activities.Add(sleep)
    
    Int morning_HourStart
    
    Int morning_HourEnd
    
    String morning_ActivityName
    
    Float morning_Priority
    
    String morning_Location
    
    Bool morning_bIsSleeping
    
    Bool morning_bIsEating
    
    Bool morning_bIsWorking
    morning_HourStart = 6
    morning_HourEnd = 8
    morning_ActivityName = "MorningRoutine"
    morning_Priority = 80.0
    morning_bIsEating = True
    schedule_Activities.Add(morning)
    
    Int work_HourStart
    
    Int work_HourEnd
    
    String work_ActivityName
    
    Float work_Priority
    
    String work_Location
    
    Bool work_bIsSleeping
    
    Bool work_bIsEating
    
    Bool work_bIsWorking
    work_HourStart = 8
    work_HourEnd = 12
    work_ActivityName = "Working"
    work_Priority = 90.0
    work_bIsWorking = True
    schedule_Activities.Add(work)
    
    Int lunch_HourStart
    
    Int lunch_HourEnd
    
    String lunch_ActivityName
    
    Float lunch_Priority
    
    String lunch_Location
    
    Bool lunch_bIsSleeping
    
    Bool lunch_bIsEating
    
    Bool lunch_bIsWorking
    lunch_HourStart = 12
    lunch_HourEnd = 13
    lunch_ActivityName = "Lunch"
    lunch_Priority = 85.0
    lunch_bIsEating = True
    schedule_Activities.Add(lunch)
    
    Int afternoon_HourStart
    
    Int afternoon_HourEnd
    
    String afternoon_ActivityName
    
    Float afternoon_Priority
    
    String afternoon_Location
    
    Bool afternoon_bIsSleeping
    
    Bool afternoon_bIsEating
    
    Bool afternoon_bIsWorking
    afternoon_HourStart = 13
    afternoon_HourEnd = 17
    afternoon_ActivityName = "Working"
    afternoon_Priority = 90.0
    afternoon_bIsWorking = True
    schedule_Activities.Add(afternoon)
    
    Int evening_HourStart
    
    Int evening_HourEnd
    
    String evening_ActivityName
    
    Float evening_Priority
    
    String evening_Location
    
    Bool evening_bIsSleeping
    
    Bool evening_bIsEating
    
    Bool evening_bIsWorking
    evening_HourStart = 17
    evening_HourEnd = 19
    evening_ActivityName = "EveningSocial"
    evening_Priority = 60.0
    schedule_Activities.Add(evening)
    
    Int leisure_HourStart
    
    Int leisure_HourEnd
    
    String leisure_ActivityName
    
    Float leisure_Priority
    
    String leisure_Location
    
    Bool leisure_bIsSleeping
    
    Bool leisure_bIsEating
    
    Bool leisure_bIsWorking
    leisure_HourStart = 19
    leisure_HourEnd = 22
    leisure_ActivityName = "Leisure"
    leisure_Priority = 50.0
    schedule_Activities.Add(leisure)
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
    
    if currentTime - schedule_LastUpdateTime < UpdateInterval
        return
    EndIf
    schedule_LastUpdateTime = currentTime
    
    Int currentHour = GetCurrentHour()
    ScheduledActivity activity = FindActivityForHour(schedule_Activities, currentHour)
    
    if activity_ActivityName != ""

        if schedule_CurrentActivityIndex < 0 || schedule.ScheduledActivity_ActivityName[schedule_CurrentActivityIndex] != activity_ActivityName
            ExecuteActivityTransition(actor, schedule, activity)
        EndIf
EndIf
    Schedules[scheduleIndex] = schedule
EndFunction

Form Function FindActivityForHour(ScheduledActivity[] activities, Int hour)
    Int i = 0
    while i < activities.Length
        ScheduledActivity act = activities[i]
        if act_HourStart <= act_HourEnd
            if hour >= act_HourStart && hour < act_HourEnd
                return act
            EndIf
        Else
            if hour >= act_HourStart || hour < act_HourEnd
                return act
            EndIf
        EndIf
        i += 1
    EndWhile
    
    Int idle_HourStart
    
    Int idle_HourEnd
    
    String idle_ActivityName
    
    Float idle_Priority
    
    String idle_Location
    
    Bool idle_bIsSleeping
    
    Bool idle_bIsEating
    
    Bool idle_bIsWorking
    idle_ActivityName = "Idle"
    idle_Priority = 10.0
    return idle
EndFunction

Function ExecuteActivityTransition(Actor actor, ActorSchedule schedule, ScheduledActivity activity)
    Int prevIndex = schedule_CurrentActivityIndex
    schedule_CurrentActivityIndex = -1
    
    Int i = 0
    while i < schedule_Activities.Length
        if schedule.ScheduledActivity_ActivityName[i] == activity_ActivityName
            schedule_CurrentActivityIndex = i
            i = schedule_Activities.Length
        EndIf
        i += 1
    EndWhile
    
    if prevIndex != schedule_CurrentActivityIndex
        RealisticAI_DebugLogger.Log("Schedule: " + actor.GetName() + " transitioning to " + activity_ActivityName)
    EndIf
EndFunction

Int Function FindScheduleIndex(Actor actor)
    Int i = 0
    while i < Schedules.Length
        if ActorSchedule_ActorRef[i] == actor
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
    if idx >= 0 && ActorSchedule_CurrentActivityIndex[idx] >= 0
        return ActorSchedule_Activities[idx][ActorSchedule_CurrentActivityIndex[idx]].ActivityName
    EndIf
    return "Unknown"
EndFunction

Function SetDynamicSchedules(Bool enabled)
    bUseDynamicSchedules = enabled
EndFunction
