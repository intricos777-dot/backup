Scriptname RealisticAI_AlchemyOverhaul extends Form

Potion[] AlchemyKnowledge_PotionRef

Ingredient[] AlchemyKnowledge_IngredientRef

String[] AlchemyKnowledge_EffectName

Float[] AlchemyKnowledge_DiscoveryChance

Float[] AlchemyKnowledge_QualityMultiplier

Int[] AlchemyKnowledge_TimesCreated

Bool[] AlchemyKnowledge_bDiscovered

Bool[] AlchemyKnowledge_bExperimentedWith
Actor[] BrewingSession_Brewer
Ingredient[] BrewingSession_Ingredients
Potion[] BrewingSession_Result
Float[] BrewingSession_Quality
Float[] BrewingSession_Duration
Float[] BrewingSession_Magnitude
Bool[] BrewingSession_bSuccess
Float ExperimentationChance = 0.15
Float QualityPerLevel = 5.0
Float DiscoveryBonus = 0.1

Function Initialize()
    RealisticAI_DebugLogger.Log("AlchemyOverhaul: Initializing alchemy system")
EndFunction

Function AttemptDiscovery(Actor alchemist, AlchemyKnowledge knowledge)
    if knowledge_bDiscovered
        return
    EndIf
    
    Float alchemySkill = alchemist.GetActorValue("Alchemy") / 100.0
    Float chance = knowledge_DiscoveryChance * (1.0 + alchemySkill)
    
    if Utility.RandomFloat(0.0, 1.0) < chance
        knowledge_bDiscovered = True
        knowledge_bExperimentedWith = True
        RealisticAI_DebugLogger.Log("AlchemyOverhaul: " + alchemist.GetName() + " discovered " + knowledge_EffectName)
    EndIf
EndFunction

Form Function StartBrewing(Actor alchemist, Ingredient[] ingredients)
    Actor session_Brewer
    Array<Ingredient> session_Ingredients
    Potion session_Result
    Float session_Quality
    Float session_Duration
    Float session_Magnitude
    Bool session_bSuccess
    session_Brewer = alchemist
    session_Ingredients = ingredients
    
    session_Quality = CalculateBrewQuality(alchemist, ingredients)
    session_Duration = CalculateBrewDuration(alchemist, ingredients)
    session_Magnitude = CalculateBrewMagnitude(alchemist, ingredients)
    session_bSuccess = AttemptBrew(alchemist, session_Quality)
    
    if session_bSuccess
        session_Result = CreatePotion(alchemist, ingredients, session)
        RealisticAI_AlchemyInterface.RegisterPotion(alchemist, session_Result)
        RealisticAI_DebugLogger.Log("AlchemyOverhaul: " + alchemist.GetName() + " brewed " + session_Result.GetName() + " (quality: " + session_Quality + ")")
    Else
        RealisticAI_DebugLogger.Log("AlchemyOverhaul: " + alchemist.GetName() + " failed to brew potion")
    EndIf
    
    ActiveSessions.Add(session)
    return session
EndFunction

Float Function CalculateBrewQuality(Actor alchemist, Ingredient[] ingredients) Global
    Float quality = 1.0
    quality += alchemist.GetActorValue("Alchemy") * QualityPerLevel / 100.0
    
    Int i = 0
    while i < ingredients.Length
        if ingredients[i] != None
            quality *= (1.0 + (ingredients[i].GetGoldValue() / 1000.0))
        EndIf
        i += 1
    EndWhile
    
    return Math.Clamp(quality, 0.5, 5.0)
EndFunction

Float Function CalculateBrewDuration(Actor alchemist, Ingredient[] ingredients) Global
    Float duration = 60.0
    duration += alchemist.GetActorValue("Alchemy") * 0.5
    return duration * (1.0 + ingredients.Length * 0.2)
EndFunction

Float Function CalculateBrewMagnitude(Actor alchemist, Ingredient[] ingredients) Global
    Float magnitude = 1.0
    magnitude += alchemist.GetActorValue("Alchemy") * 0.02
    return magnitude * (1.0 + (ingredients.Length - 1) * 0.3)
EndFunction

Bool Function AttemptBrew(Actor alchemist, Float quality) Global
    Float successChance = 0.5 + (quality * 0.1)
    return Utility.RandomFloat(0.0, 1.0) < successChance
EndFunction

Potion Function CreatePotion(Actor alchemist, Ingredient[] ingredients, BrewingSession session) Global
    return None
EndFunction

Function ShareRecipe(Actor alchemist, Actor recipient, AlchemyKnowledge recipe)
    if recipe_bDiscovered
        Potion recipientKnowledge_PotionRef
        Ingredient recipientKnowledge_IngredientRef
        String recipientKnowledge_EffectName
        Float recipientKnowledge_DiscoveryChance
        Float recipientKnowledge_QualityMultiplier
        Int recipientKnowledge_TimesCreated
        Bool recipientKnowledge_bDiscovered
        Bool recipientKnowledge_bExperimentedWith
        recipientKnowledge_EffectName = recipe_EffectName
        recipientKnowledge_DiscoveryChance = 1.0
        recipientKnowledge_bDiscovered = True
        RealisticAI_AlchemyInterface.RegisterKnowledge(recipient, recipientKnowledge)
        RealisticAI_DebugLogger.Log("AlchemyOverhaul: " + alchemist.GetName() + " shared recipe with " + recipient.GetName())
    EndIf
EndFunction
