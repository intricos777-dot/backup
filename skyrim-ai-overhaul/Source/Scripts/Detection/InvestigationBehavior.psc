Scriptname RealisticAI_InvestigationBehavior extends Form

import DebugLogger
import MathUtils

Struct InvestigationState
    Actor Investigator
    Vector3 PointOfInterest
    Float StartTime
    Float MaxDuration
    Int State
    Actor SuspectedTarget
    Array<Vector3> SearchPath
    Int CurrentPathIndex
    Bool bCompleted
EndStruct

Array<InvestigationState> ActiveInvestigations
Float BaseInvestigationDuration = 60.0
Float SearchRadius = 500.0
Int SearchPointCount = 5
Float SuspicionThreshold = 30.0

Function StartInvestigation(Actor actor, Vector3 point, Actor suspectedTarget = None)
    Int existingIdx = FindInvestigation(actor)
    if existingIdx >= 0
        ActiveInvestigations.Remove(existingIdx)
    EndIf
    
    InvestigationState inv
    inv.Investigator = actor
    inv.PointOfInterest = point
    inv.StartTime = Utility.GetCurrentRealTime()
    inv.MaxDuration = BaseInvestigationDuration
    inv.State = 0
    inv.SuspectedTarget = suspectedTarget
    inv.CurrentPathIndex = 0
    inv.bCompleted = False
    
    inv.SearchPath = GenerateSearchPath(actor, point)
    ActiveInvestigations.Add(inv)
    
    DebugLogger.Log("Investigation: " + actor.GetName() + " investigating at " + point)
EndFunction

Array<Vector3> Function GenerateSearchPath(Actor actor, Vector3 center)
    Array<Vector3> path = new Array<Vector3>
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
    
    if currentTime - inv.StartTime > inv.MaxDuration
        inv.bCompleted = True
        ActiveInvestigations[invIdx] = inv
        EndInvestigation(actor)
        return
    EndIf
    
    if actor.IsInCombat()
        inv.bCompleted = True
        ActiveInvestigations[invIdx] = inv
        EndInvestigation(actor)
        return
    EndIf
    
    if inv.SuspectedTarget != None && actor.GetDistance(inv.SuspectedTarget) < 200.0
        inv.State = 1
        DebugLogger.Log("Investigation: " + actor.GetName() + " found suspect " + inv.SuspectedTarget.GetName())
    EndIf
    
    if inv.State == 0
        MoveToNextSearchPoint(actor, inv)
    EndIf
    
    ActiveInvestigations[invIdx] = inv
EndFunction

Function MoveToNextSearchPoint(Actor actor, InvestigationState inv)
    if inv.SearchPath.Length == 0
        return
    EndIf
    
    Vector3 targetPoint = inv.SearchPath[inv.CurrentPathIndex]
    Float distance = DistanceToPoint(actor.GetPosition(), targetPoint)
    
    if distance < 100.0
        inv.CurrentPathIndex += 1
        if inv.CurrentPathIndex >= inv.SearchPath.Length
            inv.CurrentPathIndex = 0
        EndIf
    Else
        actor.MoveTo(targetPoint)
    EndIf
EndFunction

Function EndInvestigation(Actor actor)
    Int idx = FindInvestigation(actor)
    if idx >= 0
        InvestigationState inv = ActiveInvestigations[idx]
        if !inv.bCompleted
            DebugLogger.Log("Investigation: " + actor.GetName() + " investigation ended (timeout)")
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
        if ActiveInvestigations[i].Investigator == actor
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
