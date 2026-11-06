Scriptname RealisticAI_SensorySystem extends Form

Float SightConeAngle = 120.0
Float PeripheralMultiplier = 0.5
Float MaxSightRange = 8000.0
Float MaxHearingRange = 4000.0
Float StealthDetectionBonus = 0.0

Form Function EvaluateSenses(Actor observer, Actor target)
    Bool result_bCanSee
    
    Bool result_bCanHear
    
    Bool result_bCanSmell
    
    Float result_VisibilityFactor
    
    Float result_AudibilityFactor
    
    Float result_Distance
    
    Float result_AngleToTarget
    
    Float result_LightLevel
    
    Float result_NoiseLevel
    
    if observer == None || target == None
        result_bCanSee = False
        result_bCanHear = False
        return result
    EndIf
    
    result_Distance = observer.GetDistance(target)
    result_AngleToTarget = CalculateAngleToTarget(observer, target)
    result_LightLevel = GetEffectiveLightLevel(observer, target)
    result_NoiseLevel = CalculateNoiseOutput(target)
    
    result_bCanSee = CheckLineOfSight(observer, target, result)
    result_bCanHear = CheckAuditoryDetection(observer, target, result)
    
    if result_bCanSee
        result_VisibilityFactor = CalculateVisibilityFactor(observer, target, result)
    EndIf
    if result_bCanHear
        result_AudibilityFactor = result_NoiseLevel / result_Distance
    EndIf
    
    return result
EndFunction

Bool Function CheckLineOfSight(Actor observer, Actor target, SensoryInput input)
    if input_Distance > MaxSightRange
        return False
    EndIf
    
    if !observer.GetLineOfSight(target)
        return False
    EndIf
    
    Float effectiveAngle = SightConeAngle / 2.0
    if !observer.IsSneaking()
        effectiveAngle *= 0.8
    EndIf
    
    if input_AngleToTarget > effectiveAngle
        if input_AngleToTarget > effectiveAngle * 2.0
            return False
        EndIf
        if Utility.RandomFloat(0.0, 1.0) > PeripheralMultiplier
            return False
        EndIf
    EndIf
    
    return True
EndFunction

Bool Function CheckAuditoryDetection(Actor observer, Actor target, SensoryInput input)
    if input_Distance > MaxHearingRange
        return False
    EndIf
    
    Float hearingThreshold = input_NoiseLevel * 500.0
    return input_Distance <= hearingThreshold
EndFunction

Float Function CalculateAngleToTarget(Actor observer, Actor target) Global
    Vector3 obsPos = observer.GetPosition()
    Vector3 tgtPos = target.GetPosition()
    Float obsAngle = observer.GetAngle().z
    Float targetAngle = Math.Atan2(tgtPos.y - obsPos.y, tgtPos.x - obsPos.x) * 180.0 / Math.PI
    
    Float diff = Math.Abs(obsAngle - targetAngle)
    if diff > 180.0
        diff = 360.0 - diff
    EndIf
    return diff
EndFunction

Float Function GetEffectiveLightLevel(Actor observer, Actor target) Global
    Float timeOfDay = Utility.GetCurrentGameTime()
    Float dayFraction = timeOfDay - Math.Floor(timeOfDay)
    Float hour = dayFraction * 24.0
    
    if hour > 6.0 && hour < 20.0
        return 1.0
    EndIf
    return 0.3
EndFunction

Float Function CalculateNoiseOutput(Actor target) Global
    Float noise = 0.1
    
    if !target.IsSneaking()
        noise += 0.3 * (1.0 - target.GetActorValue("Sneak") / 200.0)
    EndIf
    
    Float movementSpeed = target.GetMovementSpeed() / target.GetMaxSpeed()
    noise += movementSpeed * 0.4
    
    Float inventoryWeight = target.GetInventoryWeight()
    noise += (inventoryWeight / 500.0) * 0.2
    
    return Math.Min(noise, 1.0)
EndFunction

Float Function CalculateVisibilityFactor(Actor observer, Actor target, SensoryInput input)
    Float visibility = 1.0
    
    visibility *= input_LightLevel
    
    if target.IsSneaking()
        visibility *= 0.3
    EndIf
    
    Float sneakSkill = target.GetActorValue("Sneak") / 200.0
    visibility *= (1.0 - sneakSkill)
    
    Float observerPerception = observer.GetActorValue("Perception") / 100.0
    if observerPerception > 0.0
        visibility *= observerPerception
    EndIf
    
    return Math.Clamp(visibility, 0.0, 1.0)
EndFunction
