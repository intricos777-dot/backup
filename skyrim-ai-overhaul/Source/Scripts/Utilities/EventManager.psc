Scriptname RealisticAI_EventManager extends Form

import DebugLogger

EventManager Property Instance Auto Hidden

Struct EventListener
    String EventName
    String CallbackFunction
    Bool bEnabled
EndStruct

Struct EventData
    String EventName
    Var Arg1
    Var Arg2
    Var Arg3
    Var Arg4
    Var Arg5
EndStruct

Array<EventListener> Listeners
Array<EventData> PendingEvents
Int MaxPendingEvents = 100
Bool bProcessing = False
Int EventQueueSize = 0

Function EventManager GetInstance() Global
    if Instance == None
        Instance = EventManager.CreateInstance()
    EndIf
    return Instance
EndFunction

Function RegisterForEvent(String eventName, String callbackFunction)
    if eventName == "" || callbackFunction == ""
        return
    EndIf
    
    UnregisterForEvent(eventName, callbackFunction)
    
    EventListener listener
    listener.EventName = eventName
    listener.CallbackFunction = callbackFunction
    listener.bEnabled = True
    Listeners.Add(listener)
    
    DebugLogger.Log("EventManager: Registered " + callbackFunction + " for event " + eventName)
EndFunction

Function UnregisterForEvent(String eventName, String callbackFunction)
    Int i = Listeners.Length - 1
    while i >= 0
        EventListener l = Listeners[i]
        if l.EventName == eventName && l.CallbackFunction == callbackFunction
            Listeners.Remove(i)
        EndIf
        i -= 1
    EndWhile
EndFunction

Function UnregisterAllForEvent(String eventName)
    Int i = Listeners.Length - 1
    while i >= 0
        if Listeners[i].EventName == eventName
            Listeners.Remove(i)
        EndIf
        i -= 1
    EndWhile
EndFunction

Function EnableListener(String eventName, String callbackFunction)
    Int i = 0
    while i < Listeners.Length
        EventListener l = Listeners[i]
        if l.EventName == eventName && l.CallbackFunction == callbackFunction
            l.bEnabled = True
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
        if l.EventName == eventName && l.CallbackFunction == callbackFunction
            l.bEnabled = False
            Listeners[i] = l
            return
        EndIf
        i += 1
    EndWhile
EndFunction

Function SendEvent(String eventName, Var arg1 = None, Var arg2 = None, Var arg3 = None, Var arg4 = None, Var arg5 = None)
    EventData evt
    evt.EventName = eventName
    evt.Arg1 = arg1
    evt.Arg2 = arg2
    evt.Arg3 = arg3
    evt.Arg4 = arg4
    evt.Arg5 = arg5
    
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
        if l.bEnabled && l.EventName == evt.EventName
            DebugLogger.Log("EventManager: Dispatching " + evt.EventName + " to " + l.CallbackFunction)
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
        if Listeners[i].EventName == eventName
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
