Scriptname RealisticAI_EnvironmentalSynergist extends Form

Float CurrentEnvironment_TimeOfDay

Float CurrentEnvironment_WeatherIntensity

Float CurrentEnvironment_Temperature

Float CurrentEnvironment_Precipitation

Float CurrentEnvironment_WindSpeed

Float CurrentEnvironment_LightLevel

Bool CurrentEnvironment_bIsNight

Bool CurrentEnvironment_bIsStorming

Bool CurrentEnvironment_bIsRaining

Bool CurrentEnvironment_bIsSnowing

String CurrentEnvironment_CurrentWeather
String[] EnvironmentalEffect_EffectName
Float[] EnvironmentalEffect_DetectionModifier
Float[] EnvironmentalEffect_CombatModifier
Float[] EnvironmentalEffect_MovementModifier
Float[] EnvironmentalEffect_MoraleModifier
Float[] EnvironmentalEffect_Duration
Float[] EnvironmentalEffect_Magnitude
Float UpdateInterval = 60.0
Float LastUpdateTime = 0.0

Function Initialize()
    UpdateEnvironment()
    RealisticAI_DebugLogger.Log("EnvironmentalSynergist: Initialized")
EndFunction

Function UpdateEnvironment()
    Float gameTime = Utility.GetCurrentGameTime()
    Float dayFraction = gameTime - Math.Floor(gameTime)
    Float hour = dayFraction * 24.0
    
    CurrentEnvironment_TimeOfDay = hour
    CurrentEnvironment_bIsNight = hour < 6.0 || hour >= 20.0
    
    CurrentEnvironment_WeatherIntensity = Utility.RandomFloat(0.0, 1.0)
    CurrentEnvironment_Temperature = 50.0 + (Utility.RandomFloat(-30.0, 30.0))
    CurrentEnvironment_Precipitation = CurrentEnvironment_WeatherIntensity * Utility.RandomFloat(0.0, 1.0)
    CurrentEnvironment_WindSpeed = CurrentEnvironment_WeatherIntensity * Utility.RandomFloat(0.0, 50.0)
    CurrentEnvironment_LightLevel = GetLightLevel(hour, CurrentEnvironment_WeatherIntensity)
    
    CurrentEnvironment_bIsRaining = CurrentEnvironment_Precipitation > 0.3 && CurrentEnvironment_Temperature > 32.0
    CurrentEnvironment_bIsSnowing = CurrentEnvironment_Precipitation > 0.3 && CurrentEnvironment_Temperature <= 32.0
    CurrentEnvironment_bIsStorming = CurrentEnvironment_WeatherIntensity > 0.7 && CurrentEnvironment_WindSpeed > 30.0
    
    if CurrentEnvironment_bIsStorming
        CurrentEnvironment_CurrentWeather = "Storm"
    ElseIf CurrentEnvironment_bIsRaining
        CurrentEnvironment_CurrentWeather = "Rain"
    ElseIf CurrentEnvironment_bIsSnowing
        CurrentEnvironment_CurrentWeather = "Snow"
    ElseIf CurrentEnvironment_WeatherIntensity > 0.5
        CurrentEnvironment_CurrentWeather = "Cloudy"
    Else
        CurrentEnvironment_CurrentWeather = "Clear"
    EndIf
    
    UpdateEnvironmentalEffects()
    LastUpdateTime = Utility.GetCurrentRealTime()
EndFunction

Float Function GetLightLevel(Float hour, Float weatherIntensity) Global
    if hour < 6.0 || hour >= 20.0
        return 0.2 * (1.0 - weatherIntensity * 0.5)
    ElseIf hour >= 8.0 && hour < 18.0
        return 1.0 * (1.0 - weatherIntensity * 0.3)
    EndIf
    return 0.6 * (1.0 - weatherIntensity * 0.3)
EndFunction

Function UpdateEnvironmentalEffects()
    ActiveEffects.Clear()
    
    Float detectionMod = 1.0
    Float combatMod = 1.0
    Float movementMod = 1.0
    Float moraleMod = 1.0
    
    if CurrentEnvironment_bIsNight
        detectionMod *= 0.5
        combatMod *= 0.9
    EndIf
    
    if CurrentEnvironment_bIsRaining
        detectionMod *= 0.7
        movementMod *= 0.85
        moraleMod *= 0.9
    EndIf
    
    if CurrentEnvironment_bIsSnowing
        detectionMod *= 0.6
        movementMod *= 0.7
        combatMod *= 0.85
        moraleMod *= 0.8
    EndIf
    
    if CurrentEnvironment_bIsStorming
        detectionMod *= 0.4
        movementMod *= 0.5
        combatMod *= 0.7
        moraleMod *= 0.6
    EndIf
    
    if CurrentEnvironment_WeatherIntensity > 0.5
        detectionMod *= (1.0 - CurrentEnvironment_WeatherIntensity * 0.3)
    EndIf
    
    String effect_EffectName
    
    Float effect_DetectionModifier
    
    Float effect_CombatModifier
    
    Float effect_MovementModifier
    
    Float effect_MoraleModifier
    
    Float effect_Duration
    
    Float effect_Magnitude
    effect_EffectName = "EnvironmentalModifiers"
    effect_DetectionModifier = detectionMod
    effect_CombatModifier = combatMod
    effect_MovementModifier = movementMod
    effect_MoraleModifier = moraleMod
    ActiveEffects.Add(effect)
EndFunction

Form Function GetActiveEffect(String effectName) Global
    Int i = 0
    while i < ActiveEffects.Length
        if EnvironmentalEffect_EffectName[i] == effectName
            return ActiveEffects[i]
        EndIf
        i += 1
    EndWhile
    
    String empty_EffectName
    
    Float empty_DetectionModifier
    
    Float empty_CombatModifier
    
    Float empty_MovementModifier
    
    Float empty_MoraleModifier
    
    Float empty_Duration
    
    Float empty_Magnitude
    return empty
EndFunction

Float Function GetDetectionModifier(Actor actor) Global
    EnvironmentalEffect effect = GetActiveEffect("EnvironmentalModifiers")
    if effect_EffectName != ""
        return effect_DetectionModifier
    EndIf
    return 1.0
EndFunction

Float Function GetCombatModifier(Actor actor) Global
    EnvironmentalEffect effect = GetActiveEffect("EnvironmentalModifiers")
    if effect_EffectName != ""
        return effect_CombatModifier
    EndIf
    return 1.0
EndFunction

Float Function GetMovementModifier(Actor actor) Global
    EnvironmentalEffect effect = GetActiveEffect("EnvironmentalModifiers")
    if effect_EffectName != ""
        return effect_MovementModifier
    EndIf
    return 1.0
EndFunction

String Function GetCurrentWeather() Global
    return CurrentEnvironment_CurrentWeather
EndFunction

Bool Function IsNightTime() Global
    return CurrentEnvironment_bIsNight
EndFunction

Bool Function IsStorming() Global
    return CurrentEnvironment_bIsStorming
EndFunction

Function ApplyRainAudioVisuals()
    if CurrentEnvironment_bIsRaining || CurrentEnvironment_bIsStorming
        RealisticAI_DebugLogger.Log("EnvironmentalSynergist: Rain/storm audio-visual effects active")
    EndIf
EndFunction
