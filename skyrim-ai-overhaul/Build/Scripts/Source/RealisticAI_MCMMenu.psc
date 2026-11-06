Scriptname RealisticAI_MCMMenu extends Form


Int Property API_VERSION = 1 Auto

Function OnConfigOpen()
    RealisticAI_DebugLogger.Log("MCM: Config menu opened")
EndFunction

Function OnConfigClose()
    RealisticAI_DebugLogger.Log("MCM: Config menu closed")
EndFunction

Function OnHighlight(String stateId)
    if stateId == "EnableDetection"
        RealisticAI_DebugLogger.Log("MCM: Enable/disable the detection system")
    ElseIf stateId == "EnableCombat"
        RealisticAI_DebugLogger.Log("MCM: Enable/disable the combat AI system")
    ElseIf stateId == "EnableSchedules"
        RealisticAI_DebugLogger.Log("MCM: Enable/disable NPC daily schedules")
    ElseIf stateId == "EnableDialogue"
        RealisticAI_DebugLogger.Log("MCM: Enable/disable NPC dialogue system")
    ElseIf stateId == "EnableRelationships"
        RealisticAI_DebugLogger.Log("MCM: Enable/disable relationship tracking")
    ElseIf stateId == "DebugMode"
        RealisticAI_DebugLogger.Log("MCM: Toggle debug logging")
    EndIf
EndFunction

Function OnOptionSelect(String stateId)
    if stateId == "EnableDetection"
        AIConfig.GetInstance().SetDetectionEnabled(!AIConfig.GetInstance().GetDetectionEnabled())
    ElseIf stateId == "EnableCombat"
        AIConfig.GetInstance().SetCombatEnabled(!AIConfig.GetInstance().GetCombatEnabled())
    ElseIf stateId == "EnableSchedules"
        AIConfig.GetInstance().SetSchedulesEnabled(!AIConfig.GetInstance().GetSchedulesEnabled())
    ElseIf stateId == "EnableDialogue"
        AIConfig.GetInstance().SetDialogueEnabled(!AIConfig.GetInstance().GetDialogueEnabled())
    ElseIf stateId == "EnableRelationships"
        AIConfig.GetInstance().SetRelationshipsEnabled(!AIConfig.GetInstance().GetRelationshipsEnabled())
    ElseIf stateId == "DebugMode"
        AIConfig.GetInstance().SetDebugMode(!AIConfig.GetInstance().GetDebugMode())
    EndIf
EndFunction

Function OnOptionSliderAccept(String stateId, Float value)
    if stateId == "UpdateInterval"
        AIConfig.GetInstance().SetUpdateInterval(value as Int)
    ElseIf stateId == "DetectionMultiplier"
        AIConfig.GetInstance().SetDetectionMultiplier(value)
    ElseIf stateId == "CombatDifficulty"
        AIConfig.GetInstance().SetCombatDifficulty(value)
    EndIf
EndFunction

Function OnOptionInputAccept(String stateId, String value)
EndFunction

Function OnOptionDefault(String stateId)
EndFunction

Function OnOptionHighlight(String stateId)
    OnHighlight(stateId)
EndFunction

Function OnGestureSelect(Int gesture)
EndFunction
