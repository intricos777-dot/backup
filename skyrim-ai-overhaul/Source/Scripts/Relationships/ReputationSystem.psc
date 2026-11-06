Scriptname RealisticAI_ReputationSystem extends Form

import DebugLogger
import MathUtils

Struct ReputationScore
    Actor ActorRef
    Float Honor
    Float Valor
    Float Wisdom
    Float Cruelty
    Float Deceit
    Float TotalReputation
    Int CrimesCommitted
    Int QuestsCompleted
    Int PeopleHelped
    Float LastUpdateTime
EndStruct

Array<ReputationScore> Reputations
Float ReputationDecayRate = 0.1
Float CrimePenalty = -20.0
Float GoodDeedBonus = 10.0
Float FameMultiplier = 1.0

Function InitializeActor(Actor actor)
    Int idx = FindReputationIndex(actor)
    if idx >= 0
        return
    EndIf
    
    ReputationScore rep
    rep.ActorRef = actor
    rep.Honor = 50.0
    rep.Valor = 50.0
    rep.Wisdom = 50.0
    rep.Cruelty = 0.0
    rep.Deceit = 0.0
    rep.TotalReputation = 50.0
    rep.LastUpdateTime = Utility.GetCurrentRealTime()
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
        rep.Honor = Math.Clamp(rep.Honor + delta, 0.0, 100.0)
    ElseIf trait == "Valor"
        rep.Valor = Math.Clamp(rep.Valor + delta, 0.0, 100.0)
    ElseIf trait == "Wisdom"
        rep.Wisdom = Math.Clamp(rep.Wisdom + delta, 0.0, 100.0)
    ElseIf trait == "Cruelty"
        rep.Cruelty = Math.Clamp(rep.Cruelty + delta, 0.0, 100.0)
    ElseIf trait == "Deceit"
        rep.Deceit = Math.Clamp(rep.Deceit + delta, 0.0, 100.0)
    EndIf
    
    rep.TotalReputation = CalculateTotalReputation(rep)
    rep.LastUpdateTime = Utility.GetCurrentRealTime()
    Reputations[idx] = rep
EndFunction

Float Function CalculateTotalReputation(ReputationScore rep) Global
    Float total = rep.Honor * 0.3
    total += rep.Valor * 0.2
    total += rep.Wisdom * 0.2
    total -= rep.Cruelty * 0.2
    total -= rep.Deceit * 0.1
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
        rep.PeopleHelped += 1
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
        rep.CrimesCommitted += 1
        Reputations[idx] = rep
    EndIf
EndFunction

Float Function GetReputation(Actor actor) Global
    Int idx = FindReputationIndex(actor)
    if idx >= 0
        return Reputations[idx].TotalReputation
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
        return rep.Honor
    ElseIf trait == "Valor"
        return rep.Valor
    ElseIf trait == "Wisdom"
        return rep.Wisdom
    ElseIf trait == "Cruelty"
        return rep.Cruelty
    ElseIf trait == "Deceit"
        return rep.Deceit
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
        Float timeDelta = currentTime - rep.LastUpdateTime
        if timeDelta > 86400.0
            Float decay = ReputationDecayRate * (timeDelta / 86400.0)
            rep.Honor = Math.Max(rep.Honor - decay, 50.0)
            rep.Cruelty = Math.Max(rep.Cruelty - decay, 0.0)
            rep.Deceit = Math.Max(rep.Deceit - decay, 0.0)
            rep.TotalReputation = CalculateTotalReputation(rep)
            rep.LastUpdateTime = currentTime
            Reputations[i] = rep
        EndIf
        i += 1
    EndWhile
EndFunction

Int Function FindReputationIndex(Actor actor) Global
    Int i = 0
    while i < Reputations.Length
        if Reputations[i].ActorRef == actor
            return i
        EndIf
        i += 1
    EndWhile
    return -1
EndFunction
