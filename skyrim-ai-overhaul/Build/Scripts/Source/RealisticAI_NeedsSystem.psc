Scriptname RealisticAI_NeedsSystem extends Form

Actor[] ActorNeeds_ActorRef

Float[] ActorNeeds_Hunger

Float[] ActorNeeds_Fatigue

Float[] ActorNeeds_SocialNeed

Float[] ActorNeeds_Hygiene

Float[] ActorNeeds_LastUpdateTime
Float HungerDecayRate = 1.0
Float FatigueDecayRate = 0.5
Float SocialDecayRate = 0.3
Float HygieneDecayRate = 0.2
Float UpdateInterval = 300.0

Function InitializeActor(Actor actor)
    RemoveActor(actor)
    
    Actor needs_ActorRef
    
    Float needs_Hunger
    
    Float needs_Fatigue
    
    Float needs_SocialNeed
    
    Float needs_Hygiene
    
    Float needs_LastUpdateTime
    needs_ActorRef = actor
    needs_Hunger = 0.0
    needs_Fatigue = 0.0
    needs_SocialNeed = 0.0
    needs_Hygiene = 100.0
    needs_LastUpdateTime = Utility.GetCurrentRealTime()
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
    Float delta = currentTime - needs_LastUpdateTime
    
    if delta < UpdateInterval
        return
    EndIf
    
    Float hoursPassed = delta / 3600.0
    needs_Hunger = ClampFloat(needs_Hunger + HungerDecayRate * hoursPassed, 0.0, 100.0)
    needs_Fatigue = ClampFloat(needs_Fatigue + FatigueDecayRate * hoursPassed, 0.0, 100.0)
    needs_SocialNeed = ClampFloat(needs_SocialNeed + SocialDecayRate * hoursPassed, 0.0, 100.0)
    needs_LastUpdateTime = currentTime
    NeedsList[idx] = needs
EndFunction

Function SatisfyHunger(Actor actor, Float amount)
    Int idx = FindActorNeeds(actor)
    if idx < 0
        return
    EndIf
    ActorNeeds needs = NeedsList[idx]
    needs_Hunger = ClampFloat(needs_Hunger - amount, 0.0, 100.0)
    NeedsList[idx] = needs
EndFunction

Function SatisfyFatigue(Actor actor, Float amount)
    Int idx = FindActorNeeds(actor)
    if idx < 0
        return
    EndIf
    ActorNeeds needs = NeedsList[idx]
    needs_Fatigue = ClampFloat(needs_Fatigue - amount, 0.0, 100.0)
    NeedsList[idx] = needs
EndFunction

Function SatisfySocial(Actor actor, Float amount)
    Int idx = FindActorNeeds(actor)
    if idx < 0
        return
    EndIf
    ActorNeeds needs = NeedsList[idx]
    needs_SocialNeed = ClampFloat(needs_SocialNeed - amount, 0.0, 100.0)
    NeedsList[idx] = needs
EndFunction

Float Function GetNeed(Actor actor, String needName) Global
    Int idx = FindActorNeeds(actor)
    if idx < 0
        return 0.0
    EndIf
    ActorNeeds needs = NeedsList[idx]
    if needName == "Hunger"
        return needs_Hunger
    ElseIf needName == "Fatigue"
        return needs_Fatigue
    ElseIf needName == "Social"
        return needs_SocialNeed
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
        if ActorNeeds_ActorRef[i] == actor
            NeedsList.Remove(i)
        EndIf
        i -= 1
    EndWhile
EndFunction

Int Function FindActorNeeds(Actor actor) Global
    Int i = 0
    while i < NeedsList.Length
        if ActorNeeds_ActorRef[i] == actor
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
