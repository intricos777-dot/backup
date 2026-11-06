Scriptname RealisticAI_ThreatAssessment extends Form

import DebugLogger
import MathUtils

Struct ThreatRating
    Actor Target
    Float OverallThreat
    Float DamageThreat
    Float MagicThreat
    Float RangeThreat
    Float GroupThreat
    Float DistanceFactor
    Float HealthFactor
    Float AggressionFactor
EndStruct

Float DamageWeight = 1.0
Float MagicWeight = 1.2
Float RangeWeight = 0.8
Float GroupWeight = 1.5
Float DistanceWeight = 1.0
Float HealthWeight = 0.7

ThreatRating Function AssessThreat(Actor assessor, Actor target)
    ThreatRating threat
    threat.Target = target
    
    if target == None || !target.IsValid()
        threat.OverallThreat = 0.0
        return threat
    EndIf
    
    threat.DamageThreat = CalculateDamageThreat(assessor, target)
    threat.MagicThreat = CalculateMagicThreat(target)
    threat.RangeThreat = CalculateRangeThreat(assessor, target)
    threat.GroupThreat = CalculateGroupThreat(target)
    threat.DistanceFactor = CalculateDistanceFactor(assessor, target)
    threat.HealthFactor = CalculateHealthFactor(target)
    threat.AggressionFactor = CalculateAggressionFactor(target)
    
    Float total = threat.DamageThreat * DamageWeight
    total += threat.MagicThreat * MagicWeight
    total += threat.RangeThreat * RangeWeight
    total += threat.GroupThreat * GroupWeight
    total *= threat.DistanceFactor * DistanceWeight
    total *= threat.HealthFactor * HealthWeight
    total *= threat.AggressionFactor
    
    threat.OverallThreat = total
    return threat
EndFunction

Float Function CalculateDamageThreat(Actor assessor, Actor target) Global
    Float baseDamage = 10.0
    Weapon weapon = target.GetEquippedWeapon()
    if weapon != None
        baseDamage = weapon.GetBaseDamage()
    EndIf
    
    Float skillMult = 1.0 + (target.GetActorValue("OneHanded") / 200.0)
    Float levelMult = 1.0 + (target.GetLevel() * 0.05)
    return baseDamage * skillMult * levelMult
EndFunction

Float Function CalculateMagicThreat(Actor target) Global
    Float magicka = target.GetActorValue("Magicka")
    Float destruction = target.GetActorValue("Destruction")
    if magicka > 50.0 && destruction > 20.0
        return (destruction / 100.0) * (magicka / 100.0) * 50.0
    EndIf
    return 0.0
EndFunction

Float Function CalculateRangeThreat(Actor assessor, Actor target) Global
    Float distance = assessor.GetDistance(target)
    if distance < 200.0
        return 1.5
    ElseIf distance < 500.0
        return 1.0
    ElseIf distance < 1000.0
        return 0.7
    EndIf
    return 0.4
EndFunction

Float Function CalculateGroupThreat(Actor target) Global
    Actor[] allies = target.GetActorsInRadius(500.0)
    Int count = 0
    Int i = 0
    while i < allies.Length
        if allies[i] != target && allies[i].IsValid() && !allies[i].IsDead() && allies[i].IsInCombat()
            count += 1
        EndIf
        i += 1
    EndWhile
    return 1.0 + (count * 0.5)
EndFunction

Float Function CalculateDistanceFactor(Actor assessor, Actor target) Global
    Float distance = assessor.GetDistance(target)
    if distance < 100.0
        return 2.0
    ElseIf distance < 500.0
        return 1.5
    EndIf
    return 1.0
EndFunction

Float Function CalculateHealthFactor(Actor target) Global
    Float healthPct = target.GetHealth() / target.GetMaxHealth()
    if healthPct > 0.8
        return 1.5
    ElseIf healthPct > 0.5
        return 1.0
    ElseIf healthPct > 0.3
        return 0.7
    EndIf
    return 0.4
EndFunction

Float Function CalculateAggressionFactor(Actor target) Global
    return 1.0 + (target.GetActorValue("Aggression") / 200.0)
EndFunction

Actor Function FindHighestThreat(Actor assessor, Array<Actor> targets)
    if targets.Length == 0
        return None
    EndIf
    
    Float highest = -1.0
    Actor threatActor = targets[0]
    
    Int i = 0
    while i < targets.Length
        ThreatRating threat = AssessThreat(assessor, targets[i])
        if threat.OverallThreat > highest
            highest = threat.OverallThreat
            threatActor = targets[i]
        EndIf
        i += 1
    EndWhile
    
    return threatActor
EndFunction

Function LogThreatAssessment(Actor assessor, Actor target)
    ThreatRating threat = AssessThreat(assessor, target)
    DebugLogger.Log("ThreatAssessment: " + target.GetName() + " threat=" + threat.OverallThreat + " (dmg=" + threat.DamageThreat + " mag=" + threat.MagicThreat + " grp=" + threat.GroupThreat + ")")
EndFunction
