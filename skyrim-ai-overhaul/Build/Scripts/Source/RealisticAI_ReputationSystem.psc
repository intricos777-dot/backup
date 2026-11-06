Scriptname RealisticAI_ReputationSystem extends Form

Actor[] ReputationScore_ActorRef

Float[] ReputationScore_Honor

Float[] ReputationScore_Valor

Float[] ReputationScore_Wisdom

Float[] ReputationScore_Cruelty

Float[] ReputationScore_Deceit

Float[] ReputationScore_TotalReputation

Int[] ReputationScore_CrimesCommitted

Int[] ReputationScore_QuestsCompleted

Int[] ReputationScore_PeopleHelped

Float[] ReputationScore_LastUpdateTime
Float ReputationDecayRate = 0.1
Float CrimePenalty = -20.0
Float GoodDeedBonus = 10.0
Float FameMultiplier = 1.0

Function InitializeActor(Actor actor)
    Int idx = FindReputationIndex(actor)
    if idx >= 0
        return
    EndIf
    
    Actor rep_ActorRef
    
    Float rep_Honor
    
    Float rep_Valor
    
    Float rep_Wisdom
    
    Float rep_Cruelty
    
    Float rep_Deceit
    
    Float rep_TotalReputation
    
    Int rep_CrimesCommitted
    
    Int rep_QuestsCompleted
    
    Int rep_PeopleHelped
    
    Float rep_LastUpdateTime
    rep_ActorRef = actor
    rep_Honor = 50.0
    rep_Valor = 50.0
    rep_Wisdom = 50.0
    rep_Cruelty = 0.0
    rep_Deceit = 0.0
    rep_TotalReputation = 50.0
    rep_LastUpdateTime = Utility.GetCurrentRealTime()
    Reputations.Add(rep)
EndFunction

Function ModifyReputation(Actor actor, String trait, Float delta)
    Int idx = FindReputationIndex(actor)
    if idx < 0
        InitializeActor(actor)
        idx = FindReputationIndex(actor)
    EndIf
    
    ReputationScore rep = Reputations[idx]
    
    if trait == "Honor"
        rep_Honor = Math.Clamp(rep_Honor + delta, 0.0, 100.0)
    ElseIf trait == "Valor"
        rep_Valor = Math.Clamp(rep_Valor + delta, 0.0, 100.0)
    ElseIf trait == "Wisdom"
        rep_Wisdom = Math.Clamp(rep_Wisdom + delta, 0.0, 100.0)
    ElseIf trait == "Cruelty"
        rep_Cruelty = Math.Clamp(rep_Cruelty + delta, 0.0, 100.0)
    ElseIf trait == "Deceit"
        rep_Deceit = Math.Clamp(rep_Deceit + delta, 0.0, 100.0)
    EndIf
    
    rep_TotalReputation = CalculateTotalReputation(rep)
    rep_LastUpdateTime = Utility.GetCurrentRealTime()
    Reputations[idx] = rep
EndFunction

Float Function CalculateTotalReputation(ReputationScore rep) Global
    Float total = rep_Honor * 0.3
    total += rep_Valor * 0.2
    total += rep_Wisdom * 0.2
    total -= rep_Cruelty * 0.2
    total -= rep_Deceit * 0.1
    return Math.Clamp(total, 0.0, 100.0)
EndFunction

Function CommitGoodDeed(Actor actor, String deedType)
    ModifyReputation(actor, "Honor", GoodDeedBonus * 0.5)
    if deedType == "Combat"
        ModifyReputation(actor, "Valor", GoodDeedBonus)
    ElseIf deedType == "Help"
        ModifyReputation(actor, "Wisdom", GoodDeedBonus * 0.3)
    EndIf
    
    Int idx = FindReputationIndex(actor)
    if idx >= 0
        ReputationScore rep = Reputations[idx]
        rep_PeopleHelped += 1
        Reputations[idx] = rep
    EndIf
EndFunction

Function CommitCrime(Actor actor, String crimeType)
    ModifyReputation(actor, "Honor", CrimePenalty)
    if crimeType == "Violent"
        ModifyReputation(actor, "Cruelty", 15.0)
        ModifyReputation(actor, "Valor", -10.0)
    ElseIf crimeType == "Deceit"
        ModifyReputation(actor, "Deceit", 20.0)
    EndIf
    
    Int idx = FindReputationIndex(actor)
    if idx >= 0
        ReputationScore rep = Reputations[idx]
        rep_CrimesCommitted += 1
        Reputations[idx] = rep
    EndIf
EndFunction

Float Function GetReputation(Actor actor) Global
    Int idx = FindReputationIndex(actor)
    if idx >= 0
        return ReputationScore_TotalReputation[idx]
    EndIf
    return 50.0
EndFunction

Float Function GetTrait(Actor actor, String trait) Global
    Int idx = FindReputationIndex(actor)
    if idx < 0
        return 50.0
    EndIf
    ReputationScore rep = Reputations[idx]
    if trait == "Honor"
        return rep_Honor
    ElseIf trait == "Valor"
        return rep_Valor
    ElseIf trait == "Wisdom"
        return rep_Wisdom
    ElseIf trait == "Cruelty"
        return rep_Cruelty
    ElseIf trait == "Deceit"
        return rep_Deceit
    EndIf
    return 50.0
EndFunction

String Function GetReputationLabel(Actor actor) Global
    Float rep = GetReputation(actor)
    if rep >= 80.0
        return "Revered"
    ElseIf rep >= 60.0
        return "Respected"
    ElseIf rep >= 40.0
        return "Neutral"
    ElseIf rep >= 20.0
        return "Disliked"
    EndIf
    return "Despised"
EndFunction

Function UpdateReputations()
    Float currentTime = Utility.GetCurrentRealTime()
    Int i = 0
    while i < Reputations.Length
        ReputationScore rep = Reputations[i]
        Float timeDelta = currentTime - rep_LastUpdateTime
        if timeDelta > 86400.0
            Float decay = ReputationDecayRate * (timeDelta / 86400.0)
            rep_Honor = Math.Max(rep_Honor - decay, 50.0)
            rep_Cruelty = Math.Max(rep_Cruelty - decay, 0.0)
            rep_Deceit = Math.Max(rep_Deceit - decay, 0.0)
            rep_TotalReputation = CalculateTotalReputation(rep)
            rep_LastUpdateTime = currentTime
            Reputations[i] = rep
        EndIf
        i += 1
    EndWhile
EndFunction

Int Function FindReputationIndex(Actor actor) Global
    Int i = 0
    while i < Reputations.Length
        if ReputationScore_ActorRef[i] == actor
            return i
        EndIf
        i += 1
    EndWhile
    return -1
EndFunction
