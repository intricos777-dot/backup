Scriptname RealisticAI_NeedsSystem extends Form

import DebugLogger
import MathUtils

Struct ActorNeeds
    Actor ActorRef
    Float Hunger
    Float Fatigue
    Float SocialNeed
    Float Hygiene
    Float LastUpdateTime
EndStruct

Array<ActorNeeds> NeedsList
Float HungerDecayRate = 1.0
Float FatigueDecayRate = 0.5
Float SocialDecayRate = 0.3
Float HygieneDecayRate = 0.2
Float UpdateInterval = 300.0

Function InitializeActor(Actor actor)
    RemoveActor(actor)
    
    ActorNeeds needs
    needs.ActorRef = actor
    needs.Hunger = 0.0
    needs.Fatigue = 0.0
    needs.SocialNeed = 0.0
    needs.Hygiene = 100.0
    needs.LastUpdateTime = Utility.GetCurrentRealTime()
    NeedsList.Add(needs)
EndFunction

Function UpdateNeeds(Actor actor)
    Int idx = FindActorNeeds(actor)
    if idx < 0
        InitializeActor(actor)
        return
    EndIf
    
    ActorNeeds needs = NeedsList[idx]
    Float currentTime = Utility.GetCurrentRealTime()
    Float delta = currentTime - needs.LastUpdateTime
    
    if delta < UpdateInterval
        return
    EndIf
    
    Float hoursPassed = delta / 3600.0
    needs.Hunger = ClampFloat(needs.Hunger + HungerDecayRate * hoursPassed, 0.0, 100.0)
    needs.Fatigue = ClampFloat(needs.Fatigue + FatigueDecayRate * hoursPassed, 0.0, 100.0)
    needs.SocialNeed = ClampFloat(needs.SocialNeed + SocialDecayRate * hoursPassed, 0.0, 100.0)
    needs.LastUpdateTime = currentTime
    NeedsList[idx] = needs
EndFunction

Function SatisfyHunger(Actor actor, Float amount)
    Int idx = FindActorNeeds(actor)
    if idx < 0
        return
    EndIf
    ActorNeeds needs = NeedsList[idx]
    needs.Hunger = ClampFloat(needs.Hunger - amount, 0.0, 100.0)
    NeedsList[idx] = needs
EndFunction

Function SatisfyFatigue(Actor actor, Float amount)
    Int idx = FindActorNeeds(actor)
    if idx < 0
        return
    EndIf
    ActorNeeds needs = NeedsList[idx]
    needs.Fatigue = ClampFloat(needs.Fatigue - amount, 0.0, 100.0)
    NeedsList[idx] = needs
EndFunction

Function SatisfySocial(Actor actor, Float amount)
    Int idx = FindActorNeeds(actor)
    if idx < 0
        return
    EndIf
    ActorNeeds needs = NeedsList[idx]
    needs.SocialNeed = ClampFloat(needs.SocialNeed - amount, 0.0, 100.0)
    NeedsList[idx] = needs
EndFunction

Float Function GetNeed(Actor actor, String needName) Global
    Int idx = FindActorNeeds(actor)
    if idx < 0
        return 0.0
    EndIf
    ActorNeeds needs = NeedsList[idx]
    if needName == "Hunger"
        return needs.Hunger
    ElseIf needName == "Fatigue"
        return needs.Fatigue
    ElseIf needName == "Social"
        return needs.SocialNeed
    EndIf
    return 0.0
EndFunction

Bool Function IsHungry(Actor actor) Global
    return GetNeed(actor, "Hunger") > 60.0
EndFunction

Bool Function IsTired(Actor actor) Global
    return GetNeed(actor, "Fatigue") > 60.0
EndFunction

Bool Function NeedsSocialContact(Actor actor) Global
    return GetNeed(actor, "Social") > 50.0
EndFunction

Function RemoveActor(Actor actor)
    Int i = NeedsList.Length - 1
    while i >= 0
        if NeedsList[i].ActorRef == actor
            NeedsList.Remove(i)
        EndIf
        i -= 1
    EndWhile
EndFunction

Int Function FindActorNeeds(Actor actor) Global
    Int i = 0
    while i < NeedsList.Length
        if NeedsList[i].ActorRef == actor
            return i
        EndIf
        i += 1
    EndWhile
    return -1
EndFunction

Float Function ClampFloat(Float val, Float min, Float max) Global
    if val < min
        return min
    ElseIf val > max
        return max
    EndIf
    return val
EndFunction
