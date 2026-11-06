Scriptname RealisticAI_AlchemyInterface extends Form

String[] RecipeEntry_EffectName

Ingredient[] RecipeEntry_RequiredIngredients

String[] RecipeEntry_RequiredTags

Float[] RecipeEntry_BaseDifficulty

Int[] RecipeEntry_MinSkillLevel

Bool[] RecipeEntry_bIsPoison

Bool[] RecipeEntry_bIsPotion
Actor[] KnownRecipe_Knower
String[] KnownRecipe_EffectName
Float[] KnownRecipe_Mastery
Int[] KnownRecipe_TimesBrewed
Bool[] KnownRecipe_bCanTeach
Float TeachingCost = 100.0

Function RegisterRecipe(String effectName, Ingredient[] ingredients, Float difficulty)
    Int idx = FindRecipeIndex(effectName)
    if idx >= 0
        return
    EndIf
    
    String recipe_EffectName
    
    Array<Ingredient> recipe_RequiredIngredients
    
    Array<String> recipe_RequiredTags
    
    Float recipe_BaseDifficulty
    
    Int recipe_MinSkillLevel
    
    Bool recipe_bIsPoison
    
    Bool recipe_bIsPotion
    recipe_EffectName = effectName
    recipe_RequiredIngredients = ingredients
    recipe_BaseDifficulty = difficulty
    recipe_bIsPotion = !StringUtil.Find(effectName, "Poison")
    recipe_bIsPoison = StringUtil.Find(effectName, "Poison") >= 0
    GlobalRecipes.Add(recipe)
EndFunction

Function RegisterPotion(Actor brewer, Potion potion)
    RealisticAI_DebugLogger.Log("AlchemyInterface: " + brewer.GetName() + " registered potion " + potion.GetName())
EndFunction

Function RegisterKnowledge(Actor knower, AlchemyKnowledge knowledge)
    KnownRecipe recipe
    recipe.Knower = knower
    recipe_EffectName = knowledge_EffectName
    recipe.Mastery = 0.5
    recipe.TimesBrewed = 0
    recipe.bCanTeach = True
    KnownRecipes.Add(recipe)
EndFunction

Form Function GetRecipe(String effectName) Global
    Int idx = FindRecipeIndex(effectName)
    if idx >= 0
        return GlobalRecipes[idx]
    EndIf
    String empty_EffectName
    Array<Ingredient> empty_RequiredIngredients
    Array<String> empty_RequiredTags
    Float empty_BaseDifficulty
    Int empty_MinSkillLevel
    Bool empty_bIsPoison
    Bool empty_bIsPotion
    empty_BaseDifficulty = 100.0
    return empty
EndFunction

Bool Function KnowsRecipe(Actor actor, String effectName) Global
    Int i = 0
    while i < KnownRecipes.Length
        if KnownRecipe_Knower[i] == actor && KnownRecipe_EffectName[i] == effectName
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
    
    Actor studentRecipe_Knower
    
    String studentRecipe_EffectName
    
    Float studentRecipe_Mastery
    
    Int studentRecipe_TimesBrewed
    
    Bool studentRecipe_bCanTeach
    studentRecipe_Knower = student
    studentRecipe_EffectName = effectName
    studentRecipe_Mastery = 0.3
    studentRecipe_TimesBrewed = 0
    studentRecipe_bCanTeach = False
    KnownRecipes.Add(studentRecipe)
    
    RealisticAI_DebugLogger.Log("AlchemyInterface: " + teacher.GetName() + " taught " + student.GetName() + " recipe for " + effectName)
    return True
EndFunction

Float Function GetRecipeDifficulty(String effectName) Global
    RecipeEntry recipe = GetRecipe(effectName)
    return recipe_BaseDifficulty
EndFunction

Bool Function HasIngredients(Actor brewer, String effectName) Global
    RecipeEntry recipe = GetRecipe(effectName)
    Int i = 0
    while i < recipe_RequiredIngredients.Length
        if !brewer.GetItemCount(recipe_RequiredIngredients[i])
            return False
        EndIf
        i += 1
    EndWhile
    return True
EndFunction

Function ConsumeIngredients(Actor brewer, String effectName)
    RecipeEntry recipe = GetRecipe(effectName)
    Int i = 0
    while i < recipe_RequiredIngredients.Length
        brewer.RemoveItem(recipe_RequiredIngredients[i], 1)
        i += 1
    EndWhile
EndFunction

Int Function FindRecipeIndex(String effectName) Global
    Int i = 0
    while i < GlobalRecipes.Length
        if RecipeEntry_EffectName[i] == effectName
            return i
        EndIf
        i += 1
    EndWhile
    return -1
EndFunction
