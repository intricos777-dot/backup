Scriptname RealisticAI_EnchantingOverhaul extends Form

import DebugLogger
import MathUtils

Struct EnchantmentKnowledge
    Enchantment EnchantRef
    String EffectName
    Float LearningChance
    Int TimesApplied
    Bool bKnown
    Bool bMastered
EndStruct

Struct EnchantingSession
    Actor Enchanter
    ObjectReference Item
    Enchantment TargetEnchant
    Float Quality
    Float SoulGemEfficiency
    Float ChargeReduction
    Bool bSuccess
EndStruct

Array<EnchantmentKnowledge> KnownEnchantments
Array<EnchantingSession> ActiveEnchantingSessions
Float LearningRate = 0.05
Float MasteryThreshold = 10
Float SoulGemBonus = 0.2

Function Initialize()
    DebugLogger.Log("EnchantingOverhaul: Initializing enchanting system")
EndFunction

EnchantingSession Function StartEnchanting(Actor enchanter, ObjectReference item, Enchantment enchant)
    EnchantingSession session
    session.Enchanter = enchanter
    session.Item = item
    session.TargetEnchant = enchant
    
    session.Quality = CalculateEnchantQuality(enchanter)
    session.SoulGemEfficiency = CalculateSoulGemEfficiency(enchanter, enchant)
    session.ChargeReduction = CalculateChargeReduction(enchanter)
    session.bSuccess = AttemptEnchant(enchanter, session.Quality)
    
    if session.bSuccess
        ApplyEnchantment(item, enchant, session)
        LearnEnchantment(enchanter, enchant)
        DebugLogger.Log("EnchantingOverhaul: " + enchanter.GetName() + " enchanted " + item.GetName() + " with " + enchant.GetName())
    Else
        DebugLogger.Log("EnchantingOverhaul: " + enchanter.GetName() + " failed to enchant " + item.GetName())
    EndIf
    
    ActiveEnchantingSessions.Add(session)
    return session
EndFunction

Float Function CalculateEnchantQuality(Actor enchanter) Global
    Float quality = 1.0
    quality += enchanter.GetActorValue("Enchanting") * 0.02
    quality += enchanter.GetLevel() * 0.01
    return Math.Clamp(quality, 0.5, 3.0)
EndFunction

Float Function CalculateSoulGemEfficiency(Actor enchanter, Enchantment enchant) Global
    Float efficiency = 1.0
    efficiency += enchanter.GetActorValue("Enchanting") * 0.005
    return Math.Clamp(efficiency, 0.5, 2.0)
EndFunction

Float Function CalculateChargeReduction(Actor enchanter) Global
    Float reduction = 0.0
    reduction += enchanter.GetActorValue("Enchanting") * 0.001
    return Math.Clamp(reduction, 0.0, 0.5)
EndFunction

Bool Function AttemptEnchant(Actor enchanter, Float quality) Global
    Float successChance = 0.6 + (quality * 0.1)
    return Utility.RandomFloat(0.0, 1.0) < successChance
EndFunction

Function ApplyEnchantment(ObjectReference item, Enchantment enchant, EnchantingSession session)
    DebugLogger.Log("EnchantingOverhaul: Applied " + enchant.GetName() + " to " + item.GetName())
EndFunction

Function LearnEnchantment(Actor enchanter, Enchantment enchant)
    Int idx = FindEnchantmentIndex(enchant)
    if idx < 0
        EnchantmentKnowledge knowledge
        knowledge.EnchantRef = enchant
        knowledge.EffectName = enchant.GetName()
        knowledge.LearningChance = LearningRate
        knowledge.TimesApplied = 0
        knowledge.bKnown = False
        knowledge.bMastered = False
        idx = KnownEnchantments.Length
        KnownEnchantments.Add(knowledge)
    EndIf
    
    EnchantmentKnowledge k = KnownEnchantments[idx]
    k.TimesApplied += 1
    
    if k.TimesApplied >= MasteryThreshold
        k.bMastered = True
        DebugLogger.Log("EnchantingOverhaul: " + enchanter.GetName() + " mastered " + k.EffectName)
    EndIf
    
    if Utility.RandomFloat(0.0, 1.0) < k.LearningChance
        k.bKnown = True
        DebugLogger.Log("EnchantingOverhaul: " + enchanter.GetName() + " learned " + k.EffectName)
    EndIf
    
    KnownEnchantments[idx] = k
EndFunction

Float Function GetEnchantQuality(Actor enchanter, Enchantment enchant) Global
    EnchantmentKnowledge knowledge = GetEnchantmentKnowledge(enchant)
    Float quality = 1.0
    if knowledge.bMastered
        quality *= 1.5
    ElseIf knowledge.bKnown
        quality *= 1.2
    EndIf
    return quality * CalculateEnchantQuality(enchanter)
EndFunction

EnchantmentKnowledge Function GetEnchantmentKnowledge(Enchantment enchant) Global
    Int i = 0
    while i < KnownEnchantments.Length
        if KnownEnchantments[i].EnchantRef == enchant
            return KnownEnchantments[i]
        EndIf
        i += 1
    EndWhile
    
    EnchantmentKnowledge empty
    empty.bKnown = False
    return empty
EndFunction

Int Function FindEnchantmentIndex(Enchantment enchant) Global
    Int i = 0
    while i < KnownEnchantments.Length
        if KnownEnchantments[i].EnchantRef == enchant
            return i
        EndIf
        i += 1
    EndWhile
    return -1
EndFunction
