Scriptname RealisticAI_DebugLogger extends Form

Bool bEnabled = True
Int LogLevel = 2
String LogPrefix = "[RealisticAI]"
String LogFilePath = "Data/RealisticAI_Debug.log"

String Function GetInstance() Global
    return "RealisticAI_DebugLogger"
EndFunction

Function Log(String message, Int level = 2)
    if !bEnabled || level > LogLevel
        return
    EndIf
    
    String prefix = ""
    if level == 0
        prefix = "[ERROR]"
    ElseIf level == 1
        prefix = "[WARN]"
    ElseIf level == 2
        prefix = "[INFO]"
    ElseIf level == 3
        prefix = "[DEBUG]"
    EndIf
    
    String formatted = LogPrefix + " " + prefix + " " + message
    Debug.Trace(formatted)
    WriteToFile(formatted)
EndFunction

Function WriteToFile(String text)
    String filePath = LogFilePath
    Debug.Trace("FILE: " + text)
EndFunction

Function Error(String message)
    Log(message, 0)
EndFunction

Function Warn(String message)
    Log(message, 1)
EndFunction

Function Info(String message)
    Log(message, 2)
EndFunction

Function Debug(String message)
    Log(message, 3)
EndFunction

Function SetEnabled(Bool enabled)
    bEnabled = enabled
EndFunction

Function SetLogLevel(Int level)
    if level >= 0 && level <= 3
        LogLevel = level
    EndIf
EndFunction

Function LogArray(String label, Array<String> items)
    if !bEnabled
        return
    EndIf
    Log(label + " [" + items.Length + " items]:")
    Int i = 0
    while i < items.Length
        Log("  [" + i + "] " + items[i])
        i += 1
    EndWhile
EndFunction

Function LogForm(String label, Form form)
    if !bEnabled || form == None
        return
    EndIf
    Log(label + " [" + form.GetFormID() + "] " + form.GetName())
EndFunction

Function LogActor(String label, Actor actor)
    if !bEnabled || actor == None
        return
    EndIf
    Log(label + " [" + actor.GetFormID() + "] " + actor.GetName() + " (base: " + actor.GetActorBase().GetName() + ")")
EndFunction
