Scriptname RealisticAI_EnvironmentalSynergist extends Form

import DebugLogger
import MathUtils

Struct EnvironmentState
    Float TimeOfDay
    Float WeatherIntensity
    Float Temperature
    Float Precipitation
    Float WindSpeed
    Float LightLevel
    Bool bIsNight
    Bool bIsStorming
    Bool bIsRaining
    Bool bIsSnowing
    String CurrentWeather
EndStruct

Struct EnvironmentalEffect
    String EffectName
    Float DetectionModifier
    Float CombatModifier
    Float MovementModifier
    Float MoraleModifier
    Float Duration
    Float Magnitude
EndStruct

EnvironmentState CurrentEnvironment
Array<EnvironmentalEffect> ActiveEffects
Float UpdateInterval = 60.0
Float LastUpdateTime = 0.0

Function Initialize()
    UpdateEnvironment()
    DebugLogger.Log("EnvironmentalSynergist: Initialized")
EndFunction

Function UpdateEnvironment()
    Float gameTime = Utility.GetCurrentGameTime()
    Float dayFraction = gameTime - Math.Floor(gameTime)
    Float hour = dayFraction * 24.0
    
    CurrentEnvironment.TimeOfDay = hour
    CurrentEnvironment.bIsNight = hour < 6.0 || hour >= 20.0
    
    CurrentEnvironment.WeatherIntensity = Utility.RandomFloat(0.0, 1.0)
    CurrentEnvironment.Temperature = 50.0 + (Utility.RandomFloat(-30.0, 30.0))
    CurrentEnvironment.Precipitation = CurrentEnvironment.WeatherIntensity * Utility.RandomFloat(0.0, 1.0)
    CurrentEnvironment.WindSpeed = CurrentEnvironment.WeatherIntensity * Utility.RandomFloat(0.0, 50.0)
    CurrentEnvironment.LightLevel = GetLightLevel(hour, CurrentEnvironment.WeatherIntensity)
    
    CurrentEnvironment.bIsRaining = CurrentEnvironment.Precipitation > 0.3 && CurrentEnvironment.Temperature > 32.0
    CurrentEnvironment.bIsSnowing = CurrentEnvironment.Precipitation > 0.3 && CurrentEnvironment.Temperature <= 32.0
    CurrentEnvironment.bIsStorming = CurrentEnvironment.WeatherIntensity > 0.7 && CurrentEnvironment.WindSpeed > 30.0
    
    if CurrentEnvironment.bIsStorming
        CurrentEnvironment.CurrentWeather = "Storm"
    ElseIf CurrentEnvironment.bIsRaining
        CurrentEnvironment.CurrentWeather = "Rain"
    ElseIf CurrentEnvironment.bIsSnowing
        CurrentEnvironment.CurrentWeather = "Snow"
    ElseIf CurrentEnvironment.WeatherIntensity > 0.5
        CurrentEnvironment.CurrentWeather = "Cloudy"
    Else
        CurrentEnvironment.CurrentWeather = "Clear"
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
    
    if CurrentEnvironment.bIsNight
        detectionMod *= 0.5
        combatMod *= 0.9
    EndIf
    
    if CurrentEnvironment.bIsRaining
        detectionMod *= 0.7
        movementMod *= 0.85
        moraleMod *= 0.9
    EndIf
    
    if CurrentEnvironment.bIsSnowing
        detectionMod *= 0.6
        movementMod *= 0.7
        combatMod *= 0.85
        moraleMod *= 0.8
    EndIf
    
    if CurrentEnvironment.bIsStorming
        detectionMod *= 0.4
        movementMod *= 0.5
        combatMod *= 0.7
        moraleMod *= 0.6
    EndIf
    
    if CurrentEnvironment.WeatherIntensity > 0.5
        detectionMod *= (1.0 - CurrentEnvironment.WeatherIntensity * 0.3)
    EndIf
    
    EnvironmentalEffect effect
    effect.EffectName = "EnvironmentalModifiers"
    effect.DetectionModifier = detectionMod
    effect.CombatModifier = combatMod
    effect.MovementModifier = movementMod
    effect.MoraleModifier = moraleMod
    ActiveEffects.Add(effect)
EndFunction

EnvironmentalEffect Function GetActiveEffect(String effectName) Global
    Int i = 0
    while i < ActiveEffects.Length
        if ActiveEffects[i].EffectName == effectName
            return ActiveEffects[i]
        EndIf
        i += 1
    EndWhile
    
    EnvironmentalEffect empty
    return empty
EndFunction

Float Function GetDetectionModifier(Actor actor) Global
    EnvironmentalEffect effect = GetActiveEffect("EnvironmentalModifiers")
    if effect.EffectName != ""
        return effect.DetectionModifier
    EndIf
    return 1.0
EndFunction

Float Function GetCombatModifier(Actor actor) Global
    EnvironmentalEffect effect = GetActiveEffect("EnvironmentalModifiers")
    if effect.EffectName != ""
        return effect.CombatModifier
    EndIf
    return 1.0
EndFunction

Float Function GetMovementModifier(Actor actor) Global
    EnvironmentalEffect effect = GetActiveEffect("EnvironmentalModifiers")
    if effect.EffectName != ""
        return effect.MovementModifier
    EndIf
    return 1.0
EndFunction

String Function GetCurrentWeather() Global
    return CurrentEnvironment.CurrentWeather
EndFunction

Bool Function IsNightTime() Global
    return CurrentEnvironment.bIsNight
EndFunction

Bool Function IsStorming() Global
    return CurrentEnvironment.bIsStorming
EndFunction

Function ApplyRainAudioVisuals()
    if CurrentEnvironment.bIsRaining || CurrentEnvironment.bIsStorming
        DebugLogger.Log("EnvironmentalSynergist: Rain/storm audio-visual effects active")
    EndIf
EndFunction
