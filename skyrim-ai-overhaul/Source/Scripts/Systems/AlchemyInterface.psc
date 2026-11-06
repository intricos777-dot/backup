Scriptname RealisticAI_AlchemyInterface extends Form

import DebugLogger

Struct RecipeEntry
    String EffectName
    Array<Ingredient> RequiredIngredients
    Array<String> RequiredTags
    Float BaseDifficulty
    Int MinSkillLevel
    Bool bIsPoison
    Bool bIsPotion
EndStruct

Struct KnownRecipe
    Actor Knower
    String EffectName
    Float Mastery
    Int TimesBrewed
    Bool bCanTeach
EndStruct

Array<RecipeEntry> GlobalRecipes
Array<KnownRecipe> KnownRecipes
Float TeachingCost = 100.0

Function RegisterRecipe(String effectName, Array<Ingredient> ingredients, Float difficulty)
    Int idx = FindRecipeIndex(effectName)
    if idx >= 0
        return
    EndIf
    
    RecipeEntry recipe
    recipe.EffectName = effectName
    recipe.RequiredIngredients = ingredients
    recipe.BaseDifficulty = difficulty
    recipe.bIsPotion = !StringUtil.Find(effectName, "Poison")
    recipe.bIsPoison = StringUtil.Find(effectName, "Poison") >= 0
    GlobalRecipes.Add(recipe)
EndFunction

Function RegisterPotion(Actor brewer, Potion potion)
    DebugLogger.Log("AlchemyInterface: " + brewer.GetName() + " registered potion " + potion.GetName())
EndFunction

Function RegisterKnowledge(Actor knower, AlchemyKnowledge knowledge)
    KnownRecipe recipe
    recipe.Knower = knower
    recipe.EffectName = knowledge.EffectName
    recipe.Mastery = 0.5
    recipe.TimesBrewed = 0
    recipe.bCanTeach = True
    KnownRecipes.Add(recipe)
EndFunction

RecipeEntry Function GetRecipe(String effectName) Global
    Int idx = FindRecipeIndex(effectName)
    if idx >= 0
        return GlobalRecipes[idx]
    EndIf
    RecipeEntry empty
    empty.BaseDifficulty = 100.0
    return empty
EndFunction

Bool Function KnowsRecipe(Actor actor, String effectName) Global
    Int i = 0
    while i < KnownRecipes.Length
        if KnownRecipes[i].Knower == actor && KnownRecipes[i].EffectName == effectName
            return True
        EndIf
        i += 1
    EndWhile
    return False
EndFunction

Bool Function TeachRecipe(Actor teacher, Actor student, String effectName)
    if !KnowsRecipe(teacher, effectName)
        return False
    EndIf
    
    if KnowsRecipe(student, effectName)
        return False
    EndIf
    
    KnownRecipe studentRecipe
    studentRecipe.Knower = student
    studentRecipe.EffectName = effectName
    studentRecipe.Mastery = 0.3
    studentRecipe.TimesBrewed = 0
    studentRecipe.bCanTeach = False
    KnownRecipes.Add(studentRecipe)
    
    DebugLogger.Log("AlchemyInterface: " + teacher.GetName() + " taught " + student.GetName() + " recipe for " + effectName)
    return True
EndFunction

Float Function GetRecipeDifficulty(String effectName) Global
    RecipeEntry recipe = GetRecipe(effectName)
    return recipe.BaseDifficulty
EndFunction

Bool Function HasIngredients(Actor brewer, String effectName) Global
    RecipeEntry recipe = GetRecipe(effectName)
    Int i = 0
    while i < recipe.RequiredIngredients.Length
        if !brewer.GetItemCount(recipe.RequiredIngredients[i])
            return False
        EndIf
        i += 1
    EndWhile
    return True
EndFunction

Function ConsumeIngredients(Actor brewer, String effectName)
    RecipeEntry recipe = GetRecipe(effectName)
    Int i = 0
    while i < recipe.RequiredIngredients.Length
        brewer.RemoveItem(recipe.RequiredIngredients[i], 1)
        i += 1
    EndWhile
EndFunction

Int Function FindRecipeIndex(String effectName) Global
    Int i = 0
    while i < GlobalRecipes.Length
        if GlobalRecipes[i].EffectName == effectName
            return i
        EndIf
        i += 1
    EndWhile
    return -1
EndFunction
