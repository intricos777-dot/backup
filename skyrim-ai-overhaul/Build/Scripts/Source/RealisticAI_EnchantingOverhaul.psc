Scriptname RealisticAI_EnchantingOverhaul extends Form

Enchantment[] EnchantmentKnowledge_EnchantRef

String[] EnchantmentKnowledge_EffectName

Float[] EnchantmentKnowledge_LearningChance

Int[] EnchantmentKnowledge_TimesApplied

Bool[] EnchantmentKnowledge_bKnown

Bool[] EnchantmentKnowledge_bMastered
Actor[] EnchantingSession_Enchanter
ObjectReference[] EnchantingSession_Item
Enchantment[] EnchantingSession_TargetEnchant
Float[] EnchantingSession_Quality
Float[] EnchantingSession_SoulGemEfficiency
Float[] EnchantingSession_ChargeReduction
Bool[] EnchantingSession_bSuccess
Float LearningRate = 0.05
Float MasteryThreshold = 10
Float SoulGemBonus = 0.2

Function Initialize()
    RealisticAI_DebugLogger.Log("EnchantingOverhaul: Initializing enchanting system")
EndFunction

Form Function StartEnchanting(Actor enchanter, ObjectReference item, Enchantment enchant)
    Actor session_Enchanter
    ObjectReference session_Item
    Enchantment session_TargetEnchant
    Float session_Quality
    Float session_SoulGemEfficiency
    Float session_ChargeReduction
    Bool session_bSuccess
    session_Enchanter = enchanter
    session_Item = item
    session_TargetEnchant = enchant
    
    session_Quality = CalculateEnchantQuality(enchanter)
    session_SoulGemEfficiency = CalculateSoulGemEfficiency(enchanter, enchant)
    session_ChargeReduction = CalculateChargeReduction(enchanter)
    session_bSuccess = AttemptEnchant(enchanter, session_Quality)
    
    if session_bSuccess
        ApplyEnchantment(item, enchant, session)
        LearnEnchantment(enchanter, enchant)
        RealisticAI_DebugLogger.Log("EnchantingOverhaul: " + enchanter.GetName() + " enchanted " + item.GetName() + " with " + enchant.GetName())
    Else
        RealisticAI_DebugLogger.Log("EnchantingOverhaul: " + enchanter.GetName() + " failed to enchant " + item.GetName())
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
    RealisticAI_DebugLogger.Log("EnchantingOverhaul: Applied " + enchant.GetName() + " to " + item.GetName())
EndFunction

Function LearnEnchantment(Actor enchanter, Enchantment enchant)
    Int idx = FindEnchantmentIndex(enchant)
    if idx < 0
        Enchantment knowledge_EnchantRef
        String knowledge_EffectName
        Float knowledge_LearningChance
        Int knowledge_TimesApplied
        Bool knowledge_bKnown
        Bool knowledge_bMastered
        knowledge_EnchantRef = enchant
        knowledge_EffectName = enchant.GetName()
        knowledge_LearningChance = LearningRate
        knowledge_TimesApplied = 0
        knowledge_bKnown = False
        knowledge_bMastered = False
        idx = KnownEnchantments.Length
        KnownEnchantments.Add(knowledge)
    EndIf
    
    EnchantmentKnowledge k = KnownEnchantments[idx]
    k_TimesApplied += 1
    
    if k_TimesApplied >= MasteryThreshold
        k_bMastered = True
        RealisticAI_DebugLogger.Log("EnchantingOverhaul: " + enchanter.GetName() + " mastered " + k_EffectName)
    EndIf
    
    if Utility.RandomFloat(0.0, 1.0) < k_LearningChance
        k_bKnown = True
        RealisticAI_DebugLogger.Log("EnchantingOverhaul: " + enchanter.GetName() + " learned " + k_EffectName)
    EndIf
    
    KnownEnchantments[idx] = k
EndFunction

Float Function GetEnchantQuality(Actor enchanter, Enchantment enchant) Global
    EnchantmentKnowledge knowledge = GetEnchantmentKnowledge(enchant)
    Float quality = 1.0
    if knowledge_bMastered
        quality *= 1.5
    ElseIf knowledge_bKnown
        quality *= 1.2
    EndIf
    return quality * CalculateEnchantQuality(enchanter)
EndFunction

Form Function GetEnchantmentKnowledge(Enchantment enchant) Global
    Int i = 0
    while i < KnownEnchantments.Length
        if EnchantmentKnowledge_EnchantRef[i] == enchant
            return KnownEnchantments[i]
        EndIf
        i += 1
    EndWhile
    
    Enchantment empty_EnchantRef
    
    String empty_EffectName
    
    Float empty_LearningChance
    
    Int empty_TimesApplied
    
    Bool empty_bKnown
    
    Bool empty_bMastered
    empty_bKnown = False
    return empty
EndFunction

Int Function FindEnchantmentIndex(Enchantment enchant) Global
    Int i = 0
    while i < KnownEnchantments.Length
        if EnchantmentKnowledge_EnchantRef[i] == enchant
            return i
        EndIf
        i += 1
    EndWhile
    return -1
EndFunction
