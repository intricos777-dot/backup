Scriptname RealisticAI_EventManager extends Form

EventManager Property Instance Auto Hidden

String[] EventListener_EventName

String[] EventListener_CallbackFunction

Bool[] EventListener_bEnabled
String[] EventData_EventName
Var[] EventData_Arg1
Var[] EventData_Arg2
Var[] EventData_Arg3
Var[] EventData_Arg4
Var[] EventData_Arg5
Int MaxPendingEvents = 100
Bool bProcessing = False
Int EventQueueSize = 0

EventManager Function GetInstance() Global
    if Instance == None
        Instance = RealisticAI_EventManager.CreateInstance()
    EndIf
    return Instance
EndFunction

Function RegisterForEvent(String eventName, String callbackFunction)
    if eventName == "" || callbackFunction == ""
        return
    EndIf
    
    UnregisterForEvent(eventName, callbackFunction)
    
    String listener_EventName
    
    String listener_CallbackFunction
    
    Bool listener_bEnabled
    listener_EventName = eventName
    listener_CallbackFunction = callbackFunction
    listener_bEnabled = True
    Listeners.Add(listener)
    
    RealisticAI_DebugLogger.Log("EventManager: Registered " + callbackFunction + " for event " + eventName)
EndFunction

Function UnregisterForEvent(String eventName, String callbackFunction)
    Int i = Listeners.Length - 1
    while i >= 0
        EventListener l = Listeners[i]
        if l_EventName == eventName && l_CallbackFunction == callbackFunction
            Listeners.Remove(i)
        EndIf
        i -= 1
    EndWhile
EndFunction

Function UnregisterAllForEvent(String eventName)
    Int i = Listeners.Length - 1
    while i >= 0
        if EventListener_EventName[i] == eventName
            Listeners.Remove(i)
        EndIf
        i -= 1
    EndWhile
EndFunction

Function EnableListener(String eventName, String callbackFunction)
    Int i = 0
    while i < Listeners.Length
        EventListener l = Listeners[i]
        if l_EventName == eventName && l_CallbackFunction == callbackFunction
            l_bEnabled = True
            Listeners[i] = l
            return
        EndIf
        i += 1
    EndWhile
EndFunction

Function DisableListener(String eventName, String callbackFunction)
    Int i = 0
    while i < Listeners.Length
        EventListener l = Listeners[i]
        if l_EventName == eventName && l_CallbackFunction == callbackFunction
            l_bEnabled = False
            Listeners[i] = l
            return
        EndIf
        i += 1
    EndWhile
EndFunction

Function SendEvent(String eventName, Var arg1 = None, Var arg2 = None, Var arg3 = None, Var arg4 = None, Var arg5 = None)
    String evt_EventName
    Var evt_Arg1
    Var evt_Arg2
    Var evt_Arg3
    Var evt_Arg4
    Var evt_Arg5
    evt_EventName = eventName
    evt_Arg1 = arg1
    evt_Arg2 = arg2
    evt_Arg3 = arg3
    evt_Arg4 = arg4
    evt_Arg5 = arg5
    
    if bProcessing
        if PendingEvents.Length < MaxPendingEvents
            PendingEvents.Add(evt)
        EndIf
        return
    EndIf
    
    bProcessing = True
    DispatchEvent(evt)
    ProcessPending()
    bProcessing = False
EndFunction

Function DispatchEvent(EventData evt)
    Int i = 0
    while i < Listeners.Length
        EventListener l = Listeners[i]
        if l_bEnabled && l_EventName == evt_EventName
            RealisticAI_DebugLogger.Log("EventManager: Dispatching " + evt_EventName + " to " + l_CallbackFunction)
        EndIf
        i += 1
    EndWhile
EndFunction

Function ProcessPending()
    while PendingEvents.Length > 0
        EventData evt = PendingEvents[0]
        PendingEvents.Remove(0)
        DispatchEvent(evt)
    EndWhile
EndFunction

Int Function GetListenerCount(String eventName) Global
    Int count = 0
    Int i = 0
    while i < Listeners.Length
        if EventListener_EventName[i] == eventName
            count += 1
        EndIf
        i += 1
    EndWhile
    return count
EndFunction

Function Clear()
    Listeners.Clear()
    PendingEvents.Clear()
EndFunction
