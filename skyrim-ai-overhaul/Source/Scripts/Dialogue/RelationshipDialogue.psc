Scriptname RealisticAI_RelationshipDialogue extends Form

import DebugLogger
import MathUtils

Struct RelationshipDialogueLine
    String Category
    String Line
    Float MinRelationship
    Float MaxRelationship
    Int Weight
    Array<String> ContextKeywords
EndStruct

Array<RelationshipDialogueLine> DialogueLines
Float DialogueRange = 600.0
Float DialogueChancePerMinute = 0.03

Function Initialize()
    RelationshipDialogueLine friendlyGreeting
    friendlyGreeting.Category = "Greeting"
    friendlyGreeting.Line = "Good to see you, friend!"
    friendlyGreeting.MinRelationship = 30.0
    friendlyGreeting.MaxRelationship = 100.0
    friendlyGreeting.Weight = 50
    DialogueLines.Add(friendlyGreeting)
    
    RelationshipDialogueLine neutralGreeting
    neutralGreeting.Category = "Greeting"
    neutralGreeting.Line = "Hello there."
    neutralGreeting.MinRelationship = -30.0
    neutralGreeting.MaxRelationship = 30.0
    neutralGreeting.Weight = 80
    DialogueLines.Add(neutralGreeting)
    
    RelationshipDialogueLine hostileGreeting
    hostileGreeting.Category = "Greeting"
    hostileGreeting.Line = "Stay out of my way."
    hostileGreeting.MinRelationship = -100.0
    hostileGreeting.MaxRelationship = -30.0
    hostileGreeting.Weight = 60
    DialogueLines.Add(hostileGreeting)
    
    RelationshipDialogueLine friendlyCompliment
    friendlyCompliment.Category = "Compliment"
    friendlyCompliment.Line = "You look well today."
    friendlyCompliment.MinRelationship = 40.0
    friendlyCompliment.MaxRelationship = 100.0
    friendlyCompliment.Weight = 30
    DialogueLines.Add(friendlyCompliment)
    
    RelationshipDialogueLine neutralComment
    neutralComment.Category = "Observation"
    neutralComment.Line = "Busy day, isn't it?"
    neutralComment.MinRelationship = -20.0
    neutralComment.MaxRelationship = 50.0
    neutralComment.Weight = 40
    DialogueLines.Add(neutralComment)
    
    RelationshipDialogueLine hostileThreat
    hostileThreat.Category = "Threat"
    hostileThreat.Line = "You'd better watch yourself."
    hostileThreat.MinRelationship = -100.0
    hostileThreat.MaxRelationship = -40.0
    hostileThreat.Weight = 35
    DialogueLines.Add(hostileThreat)
EndFunction

String Function GetDialogueLine(Actor speaker, Actor listener, String category = "")
    Float relationship = 0.0
    if RelationshipManager.GetInstance() != None
        relationship = RelationshipManager.GetInstance().GetRelationshipStrength(speaker, listener)
    EndIf
    
    Array<RelationshipDialogueLine> candidates = new Array<RelationshipDialogueLine>
    
    Int i = 0
    while i < DialogueLines.Length
        RelationshipDialogueLine line = DialogueLines[i]
        if category != "" && line.Category != category
            i += 1
            continue
        EndIf
        if relationship >= line.MinRelationship && relationship <= line.MaxRelationship
            candidates.Add(line)
        EndIf
        i += 1
    EndWhile
    
    if candidates.Length == 0
        return "..."
    EndIf
    
    Int totalWeight = 0
    i = 0
    while i < candidates.Length
        totalWeight += candidates[i].Weight
        i += 1
    EndWhile
    
    Int roll = Utility.RandomInt(0, totalWeight)
    Int cumulative = 0
    i = 0
    while i < candidates.Length
        cumulative += candidates[i].Weight
        if roll <= cumulative
            return candidates[i].Line
        EndIf
        i += 1
    EndWhile
    
    return candidates[candidates.Length - 1].Line
EndFunction

Bool Function ShouldInitiateDialogue(Actor speaker, Actor listener)
    if speaker == None || listener == None || speaker == listener
        return False
    EndIf
    
    if speaker.IsInCombat() || listener.IsInCombat()
        return False
    EndIf
    
    Float distance = speaker.GetDistance(listener)
    if distance > DialogueRange
        return False
    EndIf
    
    return Utility.RandomFloat(0.0, 1.0) < DialogueChancePerMinute
EndFunction

Function OnConversationStart(Actor speaker, Actor listener)
    String line = GetDialogueLine(speaker, listener)
    DebugLogger.Log("RelationshipDialogue: " + speaker.GetName() + " says '" + line + "' to " + listener.GetName())
    
    if RelationshipManager.GetInstance() != None
        RelationshipManager.GetInstance().DoFavor(speaker, listener)
    EndIf
EndFunction
