Scriptname RealisticAI_AlchemyOverhaul extends Form

import DebugLogger
import MathUtils
import AlchemyInterface

Struct AlchemyKnowledge
    Potion PotionRef
    Ingredient IngredientRef
    String EffectName
    Float DiscoveryChance
    Float QualityMultiplier
    Int TimesCreated
    Bool bDiscovered
    Bool bExperimentedWith
EndStruct

Struct BrewingSession
    Actor Brewer
    Array<Ingredient> Ingredients
    Potion Result
    Float Quality
    Float Duration
    Float Magnitude
    Bool bSuccess
EndStruct

Array<AlchemyKnowledge> KnownRecipes
Array<BrewingSession> ActiveSessions
Float ExperimentationChance = 0.15
Float QualityPerLevel = 5.0
Float DiscoveryBonus = 0.1

Function Initialize()
    DebugLogger.Log("AlchemyOverhaul: Initializing alchemy system")
EndFunction

Function AttemptDiscovery(Actor alchemist, AlchemyKnowledge knowledge)
    if knowledge.bDiscovered
        return
    EndIf
    
    Float alchemySkill = alchemist.GetActorValue("Alchemy") / 100.0
    Float chance = knowledge.DiscoveryChance * (1.0 + alchemySkill)
    
    if Utility.RandomFloat(0.0, 1.0) < chance
        knowledge.bDiscovered = True
        knowledge.bExperimentedWith = True
        DebugLogger.Log("AlchemyOverhaul: " + alchemist.GetName() + " discovered " + knowledge.EffectName)
    EndIf
EndFunction

BrewingSession Function StartBrewing(Actor alchemist, Array<Ingredient> ingredients)
    BrewingSession session
    session.Brewer = alchemist
    session.Ingredients = ingredients
    
    session.Quality = CalculateBrewQuality(alchemist, ingredients)
    session.Duration = CalculateBrewDuration(alchemist, ingredients)
    session.Magnitude = CalculateBrewMagnitude(alchemist, ingredients)
    session.bSuccess = AttemptBrew(alchemist, session.Quality)
    
    if session.bSuccess
        session.Result = CreatePotion(alchemist, ingredients, session)
        AlchemyInterface.RegisterPotion(alchemist, session.Result)
        DebugLogger.Log("AlchemyOverhaul: " + alchemist.GetName() + " brewed " + session.Result.GetName() + " (quality: " + session.Quality + ")")
    Else
        DebugLogger.Log("AlchemyOverhaul: " + alchemist.GetName() + " failed to brew potion")
    EndIf
    
    ActiveSessions.Add(session)
    return session
EndFunction

Float Function CalculateBrewQuality(Actor alchemist, Array<Ingredient> ingredients) Global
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

Float Function CalculateBrewDuration(Actor alchemist, Array<Ingredient> ingredients) Global
    Float duration = 60.0
    duration += alchemist.GetActorValue("Alchemy") * 0.5
    return duration * (1.0 + ingredients.Length * 0.2)
EndFunction

Float Function CalculateBrewMagnitude(Actor alchemist, Array<Ingredient> ingredients) Global
    Float magnitude = 1.0
    magnitude += alchemist.GetActorValue("Alchemy") * 0.02
    return magnitude * (1.0 + (ingredients.Length - 1) * 0.3)
EndFunction

Bool Function AttemptBrew(Actor alchemist, Float quality) Global
    Float successChance = 0.5 + (quality * 0.1)
    return Utility.RandomFloat(0.0, 1.0) < successChance
EndFunction

Potion Function CreatePotion(Actor alchemist, Array<Ingredient> ingredients, BrewingSession session) Global
    return None
EndFunction

Function ShareRecipe(Actor alchemist, Actor recipient, AlchemyKnowledge recipe)
    if recipe.bDiscovered
        AlchemyKnowledge recipientKnowledge
        recipientKnowledge.EffectName = recipe.EffectName
        recipientKnowledge.DiscoveryChance = 1.0
        recipientKnowledge.bDiscovered = True
        AlchemyInterface.RegisterKnowledge(recipient, recipientKnowledge)
        DebugLogger.Log("AlchemyOverhaul: " + alchemist.GetName() + " shared recipe with " + recipient.GetName())
    EndIf
EndFunction
