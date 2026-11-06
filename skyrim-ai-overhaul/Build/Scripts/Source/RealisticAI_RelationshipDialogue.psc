Scriptname RealisticAI_RelationshipDialogue extends Form

String[] RelationshipDialogueLine_Category

String[] RelationshipDialogueLine_Line

Float[] RelationshipDialogueLine_MinRelationship

Float[] RelationshipDialogueLine_MaxRelationship

Int[] RelationshipDialogueLine_Weight

String[] RelationshipDialogueLine_ContextKeywords
Float DialogueRange = 600.0
Float DialogueChancePerMinute = 0.03

Function Initialize()
    String friendlyGreeting_Category
    String friendlyGreeting_Line
    Float friendlyGreeting_MinRelationship
    Float friendlyGreeting_MaxRelationship
    Int friendlyGreeting_Weight
    Array<String> friendlyGreeting_ContextKeywords
    friendlyGreeting_Category = "Greeting"
    friendlyGreeting_Line = "Good to see you, friend!"
    friendlyGreeting_MinRelationship = 30.0
    friendlyGreeting_MaxRelationship = 100.0
    friendlyGreeting_Weight = 50
    DialogueLines.Add(friendlyGreeting)
    
    String neutralGreeting_Category
    
    String neutralGreeting_Line
    
    Float neutralGreeting_MinRelationship
    
    Float neutralGreeting_MaxRelationship
    
    Int neutralGreeting_Weight
    
    Array<String> neutralGreeting_ContextKeywords
    neutralGreeting_Category = "Greeting"
    neutralGreeting_Line = "Hello there."
    neutralGreeting_MinRelationship = -30.0
    neutralGreeting_MaxRelationship = 30.0
    neutralGreeting_Weight = 80
    DialogueLines.Add(neutralGreeting)
    
    String hostileGreeting_Category
    
    String hostileGreeting_Line
    
    Float hostileGreeting_MinRelationship
    
    Float hostileGreeting_MaxRelationship
    
    Int hostileGreeting_Weight
    
    Array<String> hostileGreeting_ContextKeywords
    hostileGreeting_Category = "Greeting"
    hostileGreeting_Line = "Stay out of my way."
    hostileGreeting_MinRelationship = -100.0
    hostileGreeting_MaxRelationship = -30.0
    hostileGreeting_Weight = 60
    DialogueLines.Add(hostileGreeting)
    
    String friendlyCompliment_Category
    
    String friendlyCompliment_Line
    
    Float friendlyCompliment_MinRelationship
    
    Float friendlyCompliment_MaxRelationship
    
    Int friendlyCompliment_Weight
    
    Array<String> friendlyCompliment_ContextKeywords
    friendlyCompliment_Category = "Compliment"
    friendlyCompliment_Line = "You look well today."
    friendlyCompliment_MinRelationship = 40.0
    friendlyCompliment_MaxRelationship = 100.0
    friendlyCompliment_Weight = 30
    DialogueLines.Add(friendlyCompliment)
    
    String neutralComment_Category
    
    String neutralComment_Line
    
    Float neutralComment_MinRelationship
    
    Float neutralComment_MaxRelationship
    
    Int neutralComment_Weight
    
    Array<String> neutralComment_ContextKeywords
    neutralComment_Category = "Observation"
    neutralComment_Line = "Busy day, isn't it?"
    neutralComment_MinRelationship = -20.0
    neutralComment_MaxRelationship = 50.0
    neutralComment_Weight = 40
    DialogueLines.Add(neutralComment)
    
    String hostileThreat_Category
    
    String hostileThreat_Line
    
    Float hostileThreat_MinRelationship
    
    Float hostileThreat_MaxRelationship
    
    Int hostileThreat_Weight
    
    Array<String> hostileThreat_ContextKeywords
    hostileThreat_Category = "Threat"
    hostileThreat_Line = "You'd better watch yourself."
    hostileThreat_MinRelationship = -100.0
    hostileThreat_MaxRelationship = -40.0
    hostileThreat_Weight = 35
    DialogueLines.Add(hostileThreat)
EndFunction

String Function GetDialogueLine(Actor speaker, Actor listener, String category = "")
    Float relationship = 0.0
    if RelationshipManager.GetInstance() != None
        relationship = RelationshipManager.GetInstance().GetRelationshipStrength(speaker, listener)
    EndIf
    
    RelationshipDialogueLine[] candidates = new Form[128]
    
    Int i = 0
    while i < DialogueLines.Length
        RelationshipDialogueLine line = DialogueLines[i]
        if category != "" && line_Category != category
            i += 1
            continue
        EndIf
        if relationship >= line_MinRelationship && relationship <= line_MaxRelationship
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
    RealisticAI_DebugLogger.Log("RelationshipDialogue: " + speaker.GetName() + " says '" + line + "' to " + listener.GetName())
    
    if RelationshipManager.GetInstance() != None
        RelationshipManager.GetInstance().DoFavor(speaker, listener)
    EndIf
EndFunction
