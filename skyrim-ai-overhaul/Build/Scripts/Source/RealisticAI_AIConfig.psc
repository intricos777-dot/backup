Scriptname RealisticAI_AIConfig extends Form


String Property ConfigPath = "Data/RealisticAI_Config.ini" Auto

Bool bEnableDetection = True
Bool bEnableCombat = True
Bool bEnableSchedules = True
Bool bEnableDialogue = True
Bool bEnableRelationships = True
Bool bDebugMode = False
Int UpdateInterval = 5
Int MaxActorsPerFrame = 20
Float DetectionMultiplier = 1.0
Float CombatDifficulty = 1.0
Float ScheduleAdherence = 1.0
Float DialogueFrequency = 1.0
Float RelationshipDecay = 0.001

Function Initialize()
    LoadConfig()
    RealisticAI_DebugLogger.Log("AIConfig: Initialized with Detection=" + bEnableDetection + " Combat=" + bEnableCombat + " Schedules=" + bEnableSchedules)
EndFunction

Function LoadConfig()
    RealisticAI_DebugLogger.Log("AIConfig: Loading from " + ConfigPath)
EndFunction

Function SaveConfig()
    RealisticAI_DebugLogger.Log("AIConfig: Saved configuration")
EndFunction

Bool Function GetDetectionEnabled() Global
    return bEnableDetection
EndFunction

Bool Function GetCombatEnabled() Global
    return bEnableCombat
EndFunction

Bool Function GetSchedulesEnabled() Global
    return bEnableSchedules
EndFunction

Bool Function GetDialogueEnabled() Global
    return bEnableDialogue
EndFunction

Bool Function GetRelationshipsEnabled() Global
    return bEnableRelationships
EndFunction

Bool Function GetDebugMode() Global
    return bDebugMode
EndFunction

Function SetDetectionEnabled(Bool enabled)
    bEnableDetection = enabled
EndFunction

Function SetCombatEnabled(Bool enabled)
    bEnableCombat = enabled
EndFunction

Function SetSchedulesEnabled(Bool enabled)
    bEnableSchedules = enabled
EndFunction

Function SetDialogueEnabled(Bool enabled)
    bEnableDialogue = enabled
EndFunction

Function SetRelationshipsEnabled(Bool enabled)
    bEnableRelationships = enabled
EndFunction

Function SetDebugMode(Bool enabled)
    bDebugMode = enabled
EndFunction
