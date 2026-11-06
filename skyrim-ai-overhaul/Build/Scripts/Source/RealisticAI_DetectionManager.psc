Scriptname RealisticAI_DetectionManager extends Form

Config RealisticAI_DetectionConfig

DetectionManager Property Instance Auto Hidden

Actor[] DetectionMemory_Target

Float[] DetectionMemory_LastKnownPosition

Float[] DetectionMemory_LastSeenTime

Int[] DetectionMemory_DetectionLevel

Int[] DetectionMemory_MemoryStrength

Bool[] DetectionMemory_bIsHostile
Float MemoryDecayRate = 0.1
Float MaxMemoryDuration = 3600.0
Float SightBaseRange = 5000.0
Float HearingBaseRange = 2000.0
Float LightSensitivity = 1.0
Float SneakSkillMultiplier = 0.5

DetectionManager Function GetInstance() Global
    if Instance == None
        Instance = DetectionManager.CreateInstance()
    EndIf
    return Instance
EndFunction

Function InitializeActor(Actor actor)
    if actor == None || !actor.IsValid()
        return
    EndIf
    
    Float sightRange = CalculateSightRange(actor)
    Float hearingRange = CalculateHearingRange(actor)
    
    actor.SetActorValue("Perception", sightRange)
    actor.SetActorValue("Hearing", hearingRange)
EndFunction

Function CalculateSightRange(Actor actor) Global
    Float baseRange = SightBaseRange
    Float lightLevel = GetLightLevel(actor)
    Float sneakSkill = actor.GetActorValue("Sneak") * SneakSkillMultiplier
    
    return baseRange * lightLevel * (1.0 - sneakSkill / 200.0)
EndFunction

Function CalculateHearingRange(Actor actor) Global
    Float baseRange = HearingBaseRange
    Float armorWeight = actor.GetInventoryWeight() * 0.1
    
    return baseRange * (1.0 - armorWeight / 1000.0)
EndFunction

Function GetLightLevel(Actor actor) Global
    ; Returns 0.0 (pitch black) to 1.0 (full daylight)
    return 1.0
EndFunction

Function UpdateDetection(Actor actor)
    if actor == None || !actor.IsValid() || actor.IsDead()
        return
    EndIf
    
    Actor[] nearby = actor.GetActorsInRadius(SightBaseRange)
    Int i = 0
    while i < nearby.Length
        Actor target = nearby[i]
        if target != actor && target.IsValid() && !target.IsDead()
            ProcessDetection(actor, target)
        EndIf
        i += 1
    EndWhile
    
    DecayMemories(actor)
EndFunction

Function ProcessDetection(Actor actor, Actor target)
    Float distance = actor.GetDistance(target)
    Float sightRange = CalculateSightRange(actor)
    Float hearingRange = CalculateHearingRange(actor)
    
    Int detectionLevel = 0
    Bool bSeen = False
    Bool bHeard = False
    
    if distance <= sightRange && HasLineOfSight(actor, target)
        Float visMod = CalculateVisibility(target)
        if visMod > 0.2
            bSeen = True
            detectionLevel = 3
        EndIf
    EndIf
    
    if !bSeen && distance <= hearingRange
        Float noiseLevel = CalculateNoiseLevel(target)
        if noiseLevel > 0.3
            bHeard = True
            detectionLevel = Math.Max(detectionLevel, 2)
        EndIf
    EndIf
    
    if detectionLevel > 0
        UpdateMemory(actor, target, detectionLevel, bSeen, bHeard)
        TriggerDetectionEvent(actor, target, detectionLevel)
    EndIf
EndFunction

Function HasLineOfSight(Actor actor, Actor target) Global
    return actor.GetLineOfSight(target)
EndFunction

Function CalculateVisibility(Actor target) Global
    Float baseVis = 1.0
    Float lightLevel = GetLightLevel(target)
    Float sneakMult = 1.0 - (target.GetActorValue("Sneak") / 200.0)
    Float isSneaking = target.IsSneaking() ? 0.3 : 1.0
    Float armorNoise = 1.0 - (target.GetInventoryWeight() / 500.0)
    
    return baseVis * lightLevel * sneakMult * isSneaking * Math.Max(armorNoise, 0.1)
EndFunction

Function CalculateNoiseLevel(Actor target) Global
    if target.IsSneaking()
        return 0.1 * (1.0 - target.GetActorValue("Sneak") / 200.0)
    EndIf
    
    Float movement = target.GetMovementSpeed() / target.GetMaxSpeed()
    Float armorNoise = target.GetInventoryWeight() / 500.0
    
    return Math.Min(movement + armorNoise, 1.0)
EndFunction

Function UpdateMemory(Actor actor, Actor target, Int detectionLevel, Bool bSeen, Bool bHeard)
    Int memIndex = FindMemoryIndex(actor, target)
    
    Actor memory_Target
    
    Float memory_LastKnownPosition
    
    Float memory_LastSeenTime
    
    Int memory_DetectionLevel
    
    Int memory_MemoryStrength
    
    Bool memory_bIsHostile
    if memIndex >= 0
        memory = DetectionMemories[memIndex]
    Else
        memory_Target = target
        memory_LastSeenTime = Utility.GetCurrentRealTime()
        memory_MemoryStrength = 0
        memory_bIsHostile = target.GetFactionRank(actor.GetFaction()) < 0
    EndIf
    
    memory_LastKnownPosition[0] = target.GetPosition().x
    memory_LastKnownPosition[1] = target.GetPosition().y
    memory_LastKnownPosition[2] = target.GetPosition().z
    memory_DetectionLevel = detectionLevel
    memory_MemoryStrength = Math.Min(memory_MemoryStrength + 10, 100)
    memory_LastSeenTime = Utility.GetCurrentRealTime()
    
    if memIndex >= 0
        DetectionMemories[memIndex] = memory
    Else
        DetectionMemories.Add(memory)
    EndIf
EndFunction

Function FindMemoryIndex(Actor actor, Actor target) Global
    Int i = 0
    while i < DetectionMemories.Length
        if DetectionMemory_Target[i] == target
            return i
        EndIf
        i += 1
    EndWhile
    return -1
EndFunction

Function DecayMemories(Actor actor)
    Float currentTime = Utility.GetCurrentRealTime()
    Int i = DetectionMemories.Length - 1
    while i >= 0
        DetectionMemory mem = DetectionMemories[i]
        Float age = currentTime - mem_LastSeenTime
        
        if age > MaxMemoryDuration || mem_MemoryStrength <= 0
            DetectionMemories.Remove(i)
        Else
            mem_MemoryStrength -= MemoryDecayRate * (age / 60.0)
            DetectionMemories[i] = mem
        EndIf
        i -= 1
    EndWhile
EndFunction

Function TriggerDetectionEvent(Actor actor, Actor target, Int level)
    EventManager mgr = RealisticAI_EventManager.GetInstance()
    if mgr != None
        mgr.SendEvent("OnDetectionChange", actor, target, level)
    EndIf
EndFunction

Function GetMemory(Actor actor, Actor target) Global
    Int index = FindMemoryIndex(actor, target)
    if index >= 0
        return DetectionMemories[index]
    EndIf
    return None
EndFunction

Function GetLastKnownPosition(Actor actor, Actor target) Global
    DetectionMemory mem = GetMemory(actor, target)
    if mem_Target != None
        Vector3 pos
        pos.x = mem_LastKnownPosition[0]
        pos.y = mem_LastKnownPosition[1]
        pos.z = mem_LastKnownPosition[2]
        return pos
    EndIf
    return Vector3(0,0,0)
EndFunction

Event OnDetectionChange(Actor actor, Actor target, Int level)
    RealisticAI_DebugLogger.Log("RealisticAI: Detection - " + actor.GetName() + " detected " + target.GetName() + " at level " + level)
EndEvent