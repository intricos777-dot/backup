Scriptname RealisticAI_TopicSystem extends Form

String[] TopicData_TopicName

String[] TopicData_Category

String[] TopicData_Keywords

Float[] TopicData_SocialWeight

Float[] TopicData_InformationWeight

Float[] TopicData_HumorWeight

Int[] TopicData_MinRelationship

Int[] TopicData_MaxDistance

Int[] TopicData_CooldownTime

Float[] TopicData_LastUsed
Float GlobalTopicCooldown = 0.5

Function Initialize()
    String greeting_TopicName
    String greeting_Category
    Array<String> greeting_Keywords
    Float greeting_SocialWeight
    Float greeting_InformationWeight
    Float greeting_HumorWeight
    Int greeting_MinRelationship
    Int greeting_MaxDistance
    Int greeting_CooldownTime
    Float greeting_LastUsed
    greeting_TopicName = "Greeting"
    greeting_Category = "Social"
    greeting_SocialWeight = 100.0
    greeting_InformationWeight = 0.0
    greeting_HumorWeight = 10.0
    greeting_MinRelationship = -100
    greeting_MaxDistance = 500
    greeting_CooldownTime = 30
    AvailableTopics.Add(greeting)
    
    String weather_TopicName
    
    String weather_Category
    
    Array<String> weather_Keywords
    
    Float weather_SocialWeight
    
    Float weather_InformationWeight
    
    Float weather_HumorWeight
    
    Int weather_MinRelationship
    
    Int weather_MaxDistance
    
    Int weather_CooldownTime
    
    Float weather_LastUsed
    weather_TopicName = "Weather"
    weather_Category = "SmallTalk"
    weather_SocialWeight = 40.0
    weather_InformationWeight = 10.0
    weather_HumorWeight = 5.0
    weather_MinRelationship = -50
    weather_MaxDistance = 800
    weather_CooldownTime = 300
    AvailableTopics.Add(weather)
    
    String rumors_TopicName
    
    String rumors_Category
    
    Array<String> rumors_Keywords
    
    Float rumors_SocialWeight
    
    Float rumors_InformationWeight
    
    Float rumors_HumorWeight
    
    Int rumors_MinRelationship
    
    Int rumors_MaxDistance
    
    Int rumors_CooldownTime
    
    Float rumors_LastUsed
    rumors_TopicName = "Rumors"
    rumors_Category = "Information"
    rumors_SocialWeight = 30.0
    rumors_InformationWeight = 80.0
    rumors_HumorWeight = 20.0
    rumors_MinRelationship = 0
    rumors_MaxDistance = 600
    rumors_CooldownTime = 600
    AvailableTopics.Add(rumors)
    
    String combatAdvice_TopicName
    
    String combatAdvice_Category
    
    Array<String> combatAdvice_Keywords
    
    Float combatAdvice_SocialWeight
    
    Float combatAdvice_InformationWeight
    
    Float combatAdvice_HumorWeight
    
    Int combatAdvice_MinRelationship
    
    Int combatAdvice_MaxDistance
    
    Int combatAdvice_CooldownTime
    
    Float combatAdvice_LastUsed
    combatAdvice_TopicName = "CombatAdvice"
    combatAdvice_Category = "Combat"
    combatAdvice_SocialWeight = 20.0
    combatAdvice_InformationWeight = 60.0
    combatAdvice_HumorWeight = 5.0
    combatAdvice_MinRelationship = 20
    combatAdvice_MaxDistance = 400
    combatAdvice_CooldownTime = 900
    AvailableTopics.Add(combatAdvice)
    
    String trade_TopicName
    
    String trade_Category
    
    Array<String> trade_Keywords
    
    Float trade_SocialWeight
    
    Float trade_InformationWeight
    
    Float trade_HumorWeight
    
    Int trade_MinRelationship
    
    Int trade_MaxDistance
    
    Int trade_CooldownTime
    
    Float trade_LastUsed
    trade_TopicName = "Trade"
    trade_Category = "Economy"
    trade_SocialWeight = 30.0
    trade_InformationWeight = 50.0
    trade_HumorWeight = 5.0
    trade_MinRelationship = -20
    trade_MaxDistance = 500
    trade_CooldownTime = 120
    AvailableTopics.Add(trade)
    
    String personal_TopicName
    
    String personal_Category
    
    Array<String> personal_Keywords
    
    Float personal_SocialWeight
    
    Float personal_InformationWeight
    
    Float personal_HumorWeight
    
    Int personal_MinRelationship
    
    Int personal_MaxDistance
    
    Int personal_CooldownTime
    
    Float personal_LastUsed
    personal_TopicName = "Personal"
    personal_Category = "Intimate"
    personal_SocialWeight = 10.0
    personal_InformationWeight = 30.0
    personal_HumorWeight = 30.0
    personal_MinRelationship = 50
    personal_MaxDistance = 300
    personal_CooldownTime = 1200
    AvailableTopics.Add(personal)
EndFunction

Form Function SelectTopic(Actor speaker, Actor listener)
    Int bestIdx = -1
    Float bestScore = -1.0
    
    Int i = 0
    while i < AvailableTopics.Length
        TopicData topic = AvailableTopics[i]
        Float currentTime = Utility.GetCurrentRealTime()
        
        if currentTime - topic_LastUsed < topic_CooldownTime
            i += 1
            continue
        EndIf
        
        Float distance = speaker.GetDistance(listener)
        if distance > topic_MaxDistance
            i += 1
            continue
        EndIf
        
        if RelationshipManager.GetInstance() != None
            Float rel = RelationshipManager.GetInstance().GetRelationshipStrength(speaker, listener)
            if rel < topic_MinRelationship
                i += 1
                continue
            EndIf
        EndIf
        
        Float score = topic_SocialWeight * Utility.RandomFloat(0.5, 1.5)
        score += topic_InformationWeight * Utility.RandomFloat(0.0, 1.0)
        score += topic_HumorWeight * Utility.RandomFloat(0.0, 1.0)
        
        if score > bestScore
            bestScore = score
            bestIdx = i
        EndIf
        i += 1
    EndWhile
    
    if bestIdx >= 0
        TopicData chosen = AvailableTopics[bestIdx]
        chosen_LastUsed = Utility.GetCurrentRealTime()
        AvailableTopics[bestIdx] = chosen
        RealisticAI_DebugLogger.Log("TopicSystem: Selected topic '" + chosen_TopicName + "' for " + speaker.GetName() + " -> " + listener.GetName())
        return chosen
    EndIf
    
    String default_TopicName
    
    String default_Category
    
    Array<String> default_Keywords
    
    Float default_SocialWeight
    
    Float default_InformationWeight
    
    Float default_HumorWeight
    
    Int default_MinRelationship
    
    Int default_MaxDistance
    
    Int default_CooldownTime
    
    Float default_LastUsed
    default_TopicName = "Silence"
    return default
EndFunction

Function ResetCooldowns()
    Int i = 0
    while i < AvailableTopics.Length
        TopicData topic = AvailableTopics[i]
        topic_LastUsed = 0.0
        AvailableTopics[i] = topic
        i += 1
    EndWhile
EndFunction
