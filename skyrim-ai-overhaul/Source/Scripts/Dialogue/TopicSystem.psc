Scriptname RealisticAI_TopicSystem extends Form

import DebugLogger

Struct TopicData
    String TopicName
    String Category
    Array<String> Keywords
    Float SocialWeight
    Float InformationWeight
    Float HumorWeight
    Int MinRelationship
    Int MaxDistance
    Int CooldownTime
    Float LastUsed
EndStruct

Array<TopicData> AvailableTopics
Float GlobalTopicCooldown = 0.5

Function Initialize()
    TopicData greeting
    greeting.TopicName = "Greeting"
    greeting.Category = "Social"
    greeting.SocialWeight = 100.0
    greeting.InformationWeight = 0.0
    greeting.HumorWeight = 10.0
    greeting.MinRelationship = -100
    greeting.MaxDistance = 500
    greeting.CooldownTime = 30
    AvailableTopics.Add(greeting)
    
    TopicData weather
    weather.TopicName = "Weather"
    weather.Category = "SmallTalk"
    weather.SocialWeight = 40.0
    weather.InformationWeight = 10.0
    weather.HumorWeight = 5.0
    weather.MinRelationship = -50
    weather.MaxDistance = 800
    weather.CooldownTime = 300
    AvailableTopics.Add(weather)
    
    TopicData rumors
    rumors.TopicName = "Rumors"
    rumors.Category = "Information"
    rumors.SocialWeight = 30.0
    rumors.InformationWeight = 80.0
    rumors.HumorWeight = 20.0
    rumors.MinRelationship = 0
    rumors.MaxDistance = 600
    rumors.CooldownTime = 600
    AvailableTopics.Add(rumors)
    
    TopicData combatAdvice
    combatAdvice.TopicName = "CombatAdvice"
    combatAdvice.Category = "Combat"
    combatAdvice.SocialWeight = 20.0
    combatAdvice.InformationWeight = 60.0
    combatAdvice.HumorWeight = 5.0
    combatAdvice.MinRelationship = 20
    combatAdvice.MaxDistance = 400
    combatAdvice.CooldownTime = 900
    AvailableTopics.Add(combatAdvice)
    
    TopicData trade
    trade.TopicName = "Trade"
    trade.Category = "Economy"
    trade.SocialWeight = 30.0
    trade.InformationWeight = 50.0
    trade.HumorWeight = 5.0
    trade.MinRelationship = -20
    trade.MaxDistance = 500
    trade.CooldownTime = 120
    AvailableTopics.Add(trade)
    
    TopicData personal
    personal.TopicName = "Personal"
    personal.Category = "Intimate"
    personal.SocialWeight = 10.0
    personal.InformationWeight = 30.0
    personal.HumorWeight = 30.0
    personal.MinRelationship = 50
    personal.MaxDistance = 300
    personal.CooldownTime = 1200
    AvailableTopics.Add(personal)
EndFunction

TopicData Function SelectTopic(Actor speaker, Actor listener)
    Int bestIdx = -1
    Float bestScore = -1.0
    
    Int i = 0
    while i < AvailableTopics.Length
        TopicData topic = AvailableTopics[i]
        Float currentTime = Utility.GetCurrentRealTime()
        
        if currentTime - topic.LastUsed < topic.CooldownTime
            i += 1
            continue
        EndIf
        
        Float distance = speaker.GetDistance(listener)
        if distance > topic.MaxDistance
            i += 1
            continue
        EndIf
        
        if RelationshipManager.GetInstance() != None
            Float rel = RelationshipManager.GetInstance().GetRelationshipStrength(speaker, listener)
            if rel < topic.MinRelationship
                i += 1
                continue
            EndIf
        EndIf
        
        Float score = topic.SocialWeight * Utility.RandomFloat(0.5, 1.5)
        score += topic.InformationWeight * Utility.RandomFloat(0.0, 1.0)
        score += topic.HumorWeight * Utility.RandomFloat(0.0, 1.0)
        
        if score > bestScore
            bestScore = score
            bestIdx = i
        EndIf
        i += 1
    EndWhile
    
    if bestIdx >= 0
        TopicData chosen = AvailableTopics[bestIdx]
        chosen.LastUsed = Utility.GetCurrentRealTime()
        AvailableTopics[bestIdx] = chosen
        DebugLogger.Log("TopicSystem: Selected topic '" + chosen.TopicName + "' for " + speaker.GetName() + " -> " + listener.GetName())
        return chosen
    EndIf
    
    TopicData default
    default.TopicName = "Silence"
    return default
EndFunction

Function ResetCooldowns()
    Int i = 0
    while i < AvailableTopics.Length
        TopicData topic = AvailableTopics[i]
        topic.LastUsed = 0.0
        AvailableTopics[i] = topic
        i += 1
    EndWhile
EndFunction
