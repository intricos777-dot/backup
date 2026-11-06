Scriptname RealisticAI_MemorySystem extends Form

Actor[] MemoryRecord_Target

Vector3[] MemoryRecord_LastKnownPosition

Float[] MemoryRecord_LastSeenTime

Float[] MemoryRecord_LastHeardTime

Int[] MemoryRecord_DetectionLevel

Float[] MemoryRecord_MemoryStrength

Float[] MemoryRecord_Confidence

Bool[] MemoryRecord_bIsHostile

Bool[] MemoryRecord_bAlertedAllies
Float DefaultMemoryDuration = 120.0
Float CombatMemoryDuration = 600.0
Float MemoryDecayRate = 2.0
Float AlertRadius = 1000.0
Int MaxMemoriesPerActor = 50

Function RecordSighting(Actor observer, Actor target, Vector3 position, Int detectionLevel)
    Int idx = FindMemory(observer, target)
    Actor mem_Target
    
    Vector3 mem_LastKnownPosition
    
    Float mem_LastSeenTime
    
    Float mem_LastHeardTime
    
    Int mem_DetectionLevel
    
    Float mem_MemoryStrength
    
    Float mem_Confidence
    
    Bool mem_bIsHostile
    
    Bool mem_bAlertedAllies
    
    if idx >= 0
        mem = GlobalMemory[idx]
    Else
        if GetMemoryCount(observer) >= MaxMemoriesPerActor
            RemoveOldestMemory(observer)
        EndIf
        mem_Target = target
        mem_bIsHostile = target.GetFactionRank(observer.GetFaction()) < 0
    EndIf
    
    mem_LastKnownPosition = position
    mem_LastSeenTime = Utility.GetCurrentRealTime()
    mem_DetectionLevel = detectionLevel
    mem_MemoryStrength = GetMaxMemoryDuration(observer, detectionLevel)
    mem_Confidence = Math.Min(mem_Confidence + 20.0, 100.0)
    
    if idx >= 0
        GlobalMemory[idx] = mem
    Else
        GlobalMemory.Add(mem)
    EndIf
    
    if detectionLevel >= 3 && !mem_bAlertedAllies
        AlertNearbyAllies(observer, target, position)
        mem_bAlertedAllies = True
        Int updateIdx = FindMemory(observer, target)
        if updateIdx >= 0
            GlobalMemory[updateIdx] = mem
        EndIf
    EndIf
EndFunction

Function RecordSound(Actor observer, Actor target, Vector3 position)
    Int idx = FindMemory(observer, target)
    MemoryRecord mem
    
    if idx >= 0
        mem = GlobalMemory[idx]
    Else
        if GetMemoryCount(observer) >= MaxMemoriesPerActor
            RemoveOldestMemory(observer)
        EndIf
        mem_Target = target
        mem_bIsHostile = target.GetFactionRank(observer.GetFaction()) < 0
    EndIf
    
    mem_LastHeardTime = Utility.GetCurrentRealTime()
    mem_LastKnownPosition = position
    mem_MemoryStrength = Math.Max(mem_MemoryStrength, 30.0)
    mem_Confidence = Math.Min(mem_Confidence + 5.0, 100.0)
    
    if idx >= 0
        GlobalMemory[idx] = mem
    Else
        GlobalMemory.Add(mem)
    EndIf
EndFunction

Function UpdateMemories(Actor observer)
    Int i = GlobalMemory.Length - 1
    while i >= 0
        MemoryRecord mem = GlobalMemory[i]
        if mem_Target == None || !mem_Target.IsValid()
            GlobalMemory.Remove(i)
            i -= 1
            continue
        EndIf
        
        Float currentTime = Utility.GetCurrentRealTime()
        Float timeSinceSeen = currentTime - mem_LastSeenTime
        Float timeSinceHeard = currentTime - mem_LastHeardTime
        
        if observer.IsInCombat() && mem_bIsHostile
            if timeSinceSeen > CombatMemoryDuration
                GlobalMemory.Remove(i)
            EndIf
        ElseIf timeSinceSeen > DefaultMemoryDuration && timeSinceHeard > DefaultMemoryDuration
            GlobalMemory.Remove(i)
        Else
            mem_MemoryStrength -= MemoryDecayRate * (Utility.GetCurrentGameTime() * 60.0)
            if mem_MemoryStrength <= 0.0
                GlobalMemory.Remove(i)
            Else
                GlobalMemory[i] = mem
            EndIf
        EndIf
        i -= 1
    EndWhile
EndFunction

Form Function GetMemory(Actor observer, Actor target) Global
    Int idx = FindMemory(observer, target)
    if idx >= 0
        return GlobalMemory[idx]
    EndIf
    Actor empty_Target
    Vector3 empty_LastKnownPosition
    Float empty_LastSeenTime
    Float empty_LastHeardTime
    Int empty_DetectionLevel
    Float empty_MemoryStrength
    Float empty_Confidence
    Bool empty_bIsHostile
    Bool empty_bAlertedAllies
    return empty
EndFunction

Vector3 Function GetLastKnownPosition(Actor observer, Actor target) Global
    MemoryRecord mem = GetMemory(observer, target)
    if mem_Target != None
        return mem_LastKnownPosition
    EndIf
    Vector3 zero
    return zero
EndFunction

Int Function FindMemory(Actor observer, Actor target) Global
    Int i = 0
    while i < GlobalMemory.Length
        if MemoryRecord_Target[i] == target
            return i
        EndIf
        i += 1
    EndWhile
    return -1
EndFunction

Int Function GetMemoryCount(Actor observer) Global
    Int count = 0
    Int i = 0
    while i < GlobalMemory.Length
        count += 1
        i += 1
    EndWhile
    return count
EndFunction

Function RemoveOldestMemory(Actor observer)
    Float oldest = Utility.GetCurrentRealTime()
    Int oldestIdx = -1
    Int i = 0
    while i < GlobalMemory.Length
        if MemoryRecord_LastSeenTime[i] < oldest
            oldest = MemoryRecord_LastSeenTime[i]
            oldestIdx = i
        EndIf
        i += 1
    EndWhile
    if oldestIdx >= 0
        GlobalMemory.Remove(oldestIdx)
    EndIf
EndFunction

Float Function GetMaxMemoryDuration(Actor observer, Int detectionLevel) Global
    if detectionLevel >= 3
        return 100.0
    ElseIf detectionLevel >= 2
        return 60.0
    EndIf
    return 30.0
EndFunction

Function AlertNearbyAllies(Actor observer, Actor target, Vector3 position)
    Actor[] nearby = observer.GetActorsInRadius(AlertRadius)
    Int i = 0
    while i < nearby.Length
        Actor ally = nearby[i]
        if ally != observer && ally.IsValid() && !ally.IsDead() && ally.GetFactionRank(observer.GetFaction()) >= 0
            RecordSighting(ally, target, position, 1)
        EndIf
        i += 1
    EndWhile
    RealisticAI_DebugLogger.Log("MemorySystem: " + observer.GetName() + " alerted allies about " + target.GetName())
EndFunction
