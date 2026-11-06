Scriptname RealisticAI_MemorySystem extends Form

import DebugLogger
import MathUtils

Struct MemoryRecord
    Actor Target
    Vector3 LastKnownPosition
    Float LastSeenTime
    Float LastHeardTime
    Int DetectionLevel
    Float MemoryStrength
    Float Confidence
    Bool bIsHostile
    Bool bAlertedAllies
EndStruct

Array<MemoryRecord> GlobalMemory
Float DefaultMemoryDuration = 120.0
Float CombatMemoryDuration = 600.0
Float MemoryDecayRate = 2.0
Float AlertRadius = 1000.0
Int MaxMemoriesPerActor = 50

Function RecordSighting(Actor observer, Actor target, Vector3 position, Int detectionLevel)
    Int idx = FindMemory(observer, target)
    MemoryRecord mem
    
    if idx >= 0
        mem = GlobalMemory[idx]
    Else
        if GetMemoryCount(observer) >= MaxMemoriesPerActor
            RemoveOldestMemory(observer)
        EndIf
        mem.Target = target
        mem.bIsHostile = target.GetFactionRank(observer.GetFaction()) < 0
    EndIf
    
    mem.LastKnownPosition = position
    mem.LastSeenTime = Utility.GetCurrentRealTime()
    mem.DetectionLevel = detectionLevel
    mem.MemoryStrength = GetMaxMemoryDuration(observer, detectionLevel)
    mem.Confidence = Math.Min(mem.Confidence + 20.0, 100.0)
    
    if idx >= 0
        GlobalMemory[idx] = mem
    Else
        GlobalMemory.Add(mem)
    EndIf
    
    if detectionLevel >= 3 && !mem.bAlertedAllies
        AlertNearbyAllies(observer, target, position)
        mem.bAlertedAllies = True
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
        mem.Target = target
        mem.bIsHostile = target.GetFactionRank(observer.GetFaction()) < 0
    EndIf
    
    mem.LastHeardTime = Utility.GetCurrentRealTime()
    mem.LastKnownPosition = position
    mem.MemoryStrength = Math.Max(mem.MemoryStrength, 30.0)
    mem.Confidence = Math.Min(mem.Confidence + 5.0, 100.0)
    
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
        if mem.Target == None || !mem.Target.IsValid()
            GlobalMemory.Remove(i)
            i -= 1
            continue
        EndIf
        
        Float currentTime = Utility.GetCurrentRealTime()
        Float timeSinceSeen = currentTime - mem.LastSeenTime
        Float timeSinceHeard = currentTime - mem.LastHeardTime
        
        if observer.IsInCombat() && mem.bIsHostile
            if timeSinceSeen > CombatMemoryDuration
                GlobalMemory.Remove(i)
            EndIf
        ElseIf timeSinceSeen > DefaultMemoryDuration && timeSinceHeard > DefaultMemoryDuration
            GlobalMemory.Remove(i)
        Else
            mem.MemoryStrength -= MemoryDecayRate * (Utility.GetCurrentGameTime() * 60.0)
            if mem.MemoryStrength <= 0.0
                GlobalMemory.Remove(i)
            Else
                GlobalMemory[i] = mem
            EndIf
        EndIf
        i -= 1
    EndWhile
EndFunction

MemoryRecord Function GetMemory(Actor observer, Actor target) Global
    Int idx = FindMemory(observer, target)
    if idx >= 0
        return GlobalMemory[idx]
    EndIf
    MemoryRecord empty
    return empty
EndFunction

Vector3 Function GetLastKnownPosition(Actor observer, Actor target) Global
    MemoryRecord mem = GetMemory(observer, target)
    if mem.Target != None
        return mem.LastKnownPosition
    EndIf
    Vector3 zero
    return zero
EndFunction

Int Function FindMemory(Actor observer, Actor target) Global
    Int i = 0
    while i < GlobalMemory.Length
        if GlobalMemory[i].Target == target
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
        if GlobalMemory[i].LastSeenTime < oldest
            oldest = GlobalMemory[i].LastSeenTime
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
    DebugLogger.Log("MemorySystem: " + observer.GetName() + " alerted allies about " + target.GetName())
EndFunction
