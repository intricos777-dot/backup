Scriptname RealisticAI_MCMConfig extends Form

import DebugLogger

Struct ConfigOption
    String Id
    String DisplayName
    String Description
    String Type
    Var DefaultValue
    Var CurrentValue
    Float MinValue
    Float MaxValue
    Array<String> Options
EndStruct

Array<ConfigOption> Options
String ConfigFilePath = "Data/RealisticAI_Config.ini"

Function Initialize()
    ConfigOption detection
    detection.Id = "EnableDetection"
    detection.DisplayName = "Enable Detection System"
    detection.Description = "Enables NPC sensory detection (sight, hearing)"
    detection.Type = "Toggle"
    detection.DefaultValue = True
    detection.CurrentValue = True
    Options.Add(detection)
    
    ConfigOption combat
    combat.Id = "EnableCombat"
    combat.DisplayName = "Enable Combat AI"
    combat.Description = "Enables advanced NPC combat tactics"
    combat.Type = "Toggle"
    combat.DefaultValue = True
    combat.CurrentValue = True
    Options.Add(combat)
    
    ConfigOption schedules
    schedules.Id = "EnableSchedules"
    schedules.DisplayName = "Enable Daily Schedules"
    schedules.Description = "Enables NPC daily routines and schedules"
    schedules.Type = "Toggle"
    schedules.DefaultValue = True
    schedules.CurrentValue = True
    Options.Add(schedules)
    
    ConfigOption dialogue
    dialogue.Id = "EnableDialogue"
    dialogue.DisplayName = "Enable Dialogue System"
    dialogue.Description = "Enables NPC-to-NPC conversations"
    dialogue.Type = "Toggle"
    dialogue.DefaultValue = True
    dialogue.CurrentValue = True
    Options.Add(dialogue)
    
    ConfigOption relationships
    relationships.Id = "EnableRelationships"
    relationships.DisplayName = "Enable Relationship Tracking"
    relationships.Description = "Tracks NPC relationships and reputations"
    relationships.Type = "Toggle"
    relationships.DefaultValue = True
    relationships.CurrentValue = True
    Options.Add(relationships)
    
    ConfigOption updateInterval
    updateInterval.Id = "UpdateInterval"
    updateInterval.DisplayName = "AI Update Interval"
    updateInterval.Description = "Seconds between AI updates"
    updateInterval.Type = "Slider"
    updateInterval.DefaultValue = 5
    updateInterval.CurrentValue = 5
    updateInterval.MinValue = 1
    updateInterval.MaxValue = 30
    Options.Add(updateInterval)
    
    ConfigOption detectionMult
    detectionMult.Id = "DetectionMultiplier"
    detectionMult.DisplayName = "Detection Range Multiplier"
    detectionMult.Description = "Multiplier for NPC detection range"
    detectionMult.Type = "Slider"
    detectionMult.DefaultValue = 1.0
    detectionMult.CurrentValue = 1.0
    detectionMult.MinValue = 0.1
    detectionMult.MaxValue = 5.0
    Options.Add(detectionMult)
    
    ConfigOption combatDiff
    combatDiff.Id = "CombatDifficulty"
    combatDiff.DisplayName = "Combat Difficulty"
    combatDiff.Description = "Multiplier for NPC combat effectiveness"
    combatDiff.Type = "Slider"
    combatDiff.DefaultValue = 1.0
    combatDiff.CurrentValue = 1.0
    combatDiff.MinValue = 0.1
    combatDiff.MaxValue = 5.0
    Options.Add(combatDiff)
    
    ConfigOption debug
    debug.Id = "DebugMode"
    debug.DisplayName = "Debug Mode"
    debug.Description = "Enable debug logging to console"
    debug.Type = "Toggle"
    debug.DefaultValue = False
    debug.CurrentValue = False
    Options.Add(debug)
EndFunction

Var Function GetValue(String optionId) Global
    Int i = 0
    while i < Options.Length
        if Options[i].Id == optionId
            return Options[i].CurrentValue
        EndIf
        i += 1
    EndWhile
    return None
EndFunction

Function SetValue(String optionId, Var value)
    Int i = 0
    while i < Options.Length
        if Options[i].Id == optionId
            Options[i].CurrentValue = value
            SaveConfig()
            return
        EndIf
        i += 1
    EndWhile
EndFunction

Function SaveConfig()
    DebugLogger.Log("MCMConfig: Saving configuration to " + ConfigFilePath)
EndFunction

Function LoadConfig()
    DebugLogger.Log("MCMConfig: Loading configuration from " + ConfigFilePath)
EndFunction
