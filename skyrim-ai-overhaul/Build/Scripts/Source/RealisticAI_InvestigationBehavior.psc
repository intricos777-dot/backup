Scriptname RealisticAI_InvestigationBehavior extends Form

Actor[] InvestigationState_Investigator

Vector3[] InvestigationState_PointOfInterest

Float[] InvestigationState_StartTime

Float[] InvestigationState_MaxDuration

Int[] InvestigationState_State

Actor[] InvestigationState_SuspectedTarget

Vector3[] InvestigationState_SearchPath

Int[] InvestigationState_CurrentPathIndex

Bool[] InvestigationState_bCompleted
Float BaseInvestigationDuration = 60.0
Float SearchRadius = 500.0
Int SearchPointCount = 5
Float SuspicionThreshold = 30.0

Function StartInvestigation(Actor actor, Vector3 point, Actor suspectedTarget = None)
    Int existingIdx = FindInvestigation(actor)
    if existingIdx >= 0
        ActiveInvestigations.Remove(existingIdx)
    EndIf
    
    Actor inv_Investigator
    
    Vector3 inv_PointOfInterest
    
    Float inv_StartTime
    
    Float inv_MaxDuration
    
    Int inv_State
    
    Actor inv_SuspectedTarget
    
    Array<Vector3> inv_SearchPath
    
    Int inv_CurrentPathIndex
    
    Bool inv_bCompleted
    inv_Investigator = actor
    inv_PointOfInterest = point
    inv_StartTime = Utility.GetCurrentRealTime()
    inv_MaxDuration = BaseInvestigationDuration
    inv_State = 0
    inv_SuspectedTarget = suspectedTarget
    inv_CurrentPathIndex = 0
    inv_bCompleted = False
    
    inv_SearchPath = GenerateSearchPath(actor, point)
    ActiveInvestigations.Add(inv)
    
    RealisticAI_DebugLogger.Log("Investigation: " + actor.GetName() + " investigating at " + point)
EndFunction

Vector3[] Function GenerateSearchPath(Actor actor, Vector3 center)
    Vector3[] path = new Vector3[]
    path.Add(center)
    
    Int i = 0
    while i < SearchPointCount
        Float angle = (360.0 / SearchPointCount) * i
        Float rad = angle * Math.PI / 180.0
        Float offsetX = Math.Cos(rad) * SearchRadius * Utility.RandomFloat(0.5, 1.0)
        Float offsetY = Math.Sin(rad) * SearchRadius * Utility.RandomFloat(0.5, 1.0)
        
        Vector3 point
        point.x = center.x + offsetX
        point.y = center.y + offsetY
        point.z = center.z
        path.Add(point)
        i += 1
    EndWhile
    
    return path
EndFunction

Function UpdateInvestigation(Actor actor)
    Int invIdx = FindInvestigation(actor)
    if invIdx < 0
        return
    EndIf
    
    InvestigationState inv = ActiveInvestigations[invIdx]
    Float currentTime = Utility.GetCurrentRealTime()
    
    if currentTime - inv_StartTime > inv_MaxDuration
        inv_bCompleted = True
        ActiveInvestigations[invIdx] = inv
        EndInvestigation(actor)
        return
    EndIf
    
    if actor.IsInCombat()
        inv_bCompleted = True
        ActiveInvestigations[invIdx] = inv
        EndInvestigation(actor)
        return
    EndIf
    
    if inv_SuspectedTarget != None && actor.GetDistance(inv_SuspectedTarget) < 200.0
        inv_State = 1
        RealisticAI_DebugLogger.Log("Investigation: " + actor.GetName() + " found suspect " + inv_SuspectedTarget.GetName())
    EndIf
    
    if inv_State == 0
        MoveToNextSearchPoint(actor, inv)
    EndIf
    
    ActiveInvestigations[invIdx] = inv
EndFunction

Function MoveToNextSearchPoint(Actor actor, InvestigationState inv)
    if inv_SearchPath.Length == 0
        return
    EndIf
    
    Vector3 targetPoint = inv_SearchPath[inv_CurrentPathIndex]
    Float distance = DistanceToPoint(actor.GetPosition(), targetPoint)
    
    if distance < 100.0
        inv_CurrentPathIndex += 1
        if inv_CurrentPathIndex >= inv_SearchPath.Length
            inv_CurrentPathIndex = 0
        EndIf
    Else
        actor.MoveTo(targetPoint)
    EndIf
EndFunction

Function EndInvestigation(Actor actor)
    Int idx = FindInvestigation(actor)
    if idx >= 0
        InvestigationState inv = ActiveInvestigations[idx]
        if !inv_bCompleted
            RealisticAI_DebugLogger.Log("Investigation: " + actor.GetName() + " investigation ended (timeout)")
        EndIf
        ActiveInvestigations.Remove(idx)
    EndIf
EndFunction

Bool Function IsInvestigating(Actor actor) Global
    return FindInvestigation(actor) >= 0
EndFunction

Int Function FindInvestigation(Actor actor) Global
    Int i = 0
    while i < ActiveInvestigations.Length
        if InvestigationState_Investigator[i] == actor
            return i
        EndIf
        i += 1
    EndWhile
    return -1
EndFunction

Float Function DistanceToPoint(Vector3 a, Vector3 b) Global
    Float dx = a.x - b.x
    Float dy = a.y - b.y
    Float dz = a.z - b.z
    return Math.Sqrt(dx * dx + dy * dy + dz * dz)
EndFunction
