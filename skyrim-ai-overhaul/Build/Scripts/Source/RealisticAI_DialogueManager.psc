Scriptname RealisticAI_DialogueManager extends Form

DialogueManager Property Instance Auto Hidden

Actor[] ActorDialogueState_ActorRef

Actor[] ActorDialogueState_CurrentTarget

DialogueTopic[] ActorDialogueState_AvailableTopics

Int[] ActorDialogueState_CurrentTopicIndex

Float[] ActorDialogueState_LastDialogueTime

Float[] ActorDialogueState_DialogueCooldown

Bool[] ActorDialogueState_bInDialogue
Float BaseDialogueChance = 0.05
Float DialogueRadius = 800.0
Float MinDialogueInterval = 30.0

DialogueManager Function GetInstance() Global
    if Instance == None
        Instance = DialogueManager.CreateInstance()
    EndIf
    return Instance
EndFunction

Function InitializeActor(Actor actor)
    if actor == None || !actor.IsValid()
        return
    EndIf
    
    Actor state_ActorRef
    
    Actor state_CurrentTarget
    
    Array<DialogueTopic> state_AvailableTopics
    
    Int state_CurrentTopicIndex
    
    Float state_LastDialogueTime
    
    Float state_DialogueCooldown
    
    Bool state_bInDialogue
    state_ActorRef = actor
    state_LastDialogueTime = 0.0
    state_DialogueCooldown = MinDialogueInterval
    state_bInDialogue = False
    state_AvailableTopics = GenerateTopicsForActor(actor)
    DialogueStates.Add(state)
EndFunction

Form[] Function GenerateTopicsForActor(Actor actor)
    DialogueTopic[] topics = new Form[128]
    
    String greeting_TopicName
    
    Float greeting_SocialWeight
    
    String greeting_Category
    
    Array<String> greeting_Keywords
    
    Array<String> greeting_ResponseLines
    
    Bool greeting_bRequiresRelationship
    
    Float greeting_MinRelationship
    
    Int greeting_CooldownSeconds
    
    Float greeting_LastUsedTime
    greeting_TopicName = "Greeting"
    greeting_SocialWeight = 100.0
    greeting_Category = "Social"
    greeting_CooldownSeconds = 60
    topics.Add(greeting)
    
    String weather_TopicName
    
    Float weather_SocialWeight
    
    String weather_Category
    
    Array<String> weather_Keywords
    
    Array<String> weather_ResponseLines
    
    Bool weather_bRequiresRelationship
    
    Float weather_MinRelationship
    
    Int weather_CooldownSeconds
    
    Float weather_LastUsedTime
    weather_TopicName = "Weather"
    weather_SocialWeight = 30.0
    weather_Category = "SmallTalk"
    weather_CooldownSeconds = 300
    topics.Add(weather)
    
    String localNews_TopicName
    
    Float localNews_SocialWeight
    
    String localNews_Category
    
    Array<String> localNews_Keywords
    
    Array<String> localNews_ResponseLines
    
    Bool localNews_bRequiresRelationship
    
    Float localNews_MinRelationship
    
    Int localNews_CooldownSeconds
    
    Float localNews_LastUsedTime
    localNews_TopicName = "LocalNews"
    localNews_SocialWeight = 50.0
    localNews_Category = "Information"
    localNews_CooldownSeconds = 600
    topics.Add(localNews)
    
    String trade_TopicName
    
    Float trade_SocialWeight
    
    String trade_Category
    
    Array<String> trade_Keywords
    
    Array<String> trade_ResponseLines
    
    Bool trade_bRequiresRelationship
    
    Float trade_MinRelationship
    
    Int trade_CooldownSeconds
    
    Float trade_LastUsedTime
    trade_TopicName = "Trade"
    trade_SocialWeight = 40.0
    trade_Category = "Economy"
    trade_CooldownSeconds = 120
    topics.Add(trade)
    
    return topics
EndFunction

Function UpdateDialogue(Actor actor)
    if actor == None || !actor.IsValid() || actor.IsDead() || actor.IsInCombat()
        return
    EndIf
    
    Int stateIdx = FindStateIndex(actor)
    if stateIdx < 0
        return
    EndIf
    
    ActorDialogueState state = DialogueStates[stateIdx]
    Float currentTime = Utility.GetCurrentRealTime()
    
    if currentTime - state_LastDialogueTime < state_DialogueCooldown
        DialogueStates[stateIdx] = state
        return
    EndIf
    
    Actor[] nearby = actor.GetActorsInRadius(DialogueRadius)
    Int i = 0
    while i < nearby.Length
        Actor target = nearby[i]
        if target != actor && target.IsValid() && !target.IsDead() && !target.IsInCombat()
            if ShouldInitiateDialogue(actor, target, stateIdx)
                state_CurrentTarget = target
                state_LastDialogueTime = currentTime
                state_bInDialogue = True
                SelectTopic(actor, target, stateIdx)
                i = nearby.Length
            EndIf
        EndIf
        i += 1
    EndWhile
    
    DialogueStates[stateIdx] = state
EndFunction

Bool Function ShouldInitiateDialogue(Actor actor, Actor target, Int stateIdx)
    Float chance = BaseDialogueChance
    ActorDialogueState state = DialogueStates[stateIdx]
    
    if RelationshipManager.GetInstance() != None
        Float rel = RelationshipManager.GetInstance().GetRelationshipStrength(actor, target)
        chance += rel * 0.02
    EndIf
    
    return Utility.RandomFloat(0.0, 1.0) < chance
EndFunction

Function SelectTopic(Actor actor, Actor target, Int stateIdx)
    ActorDialogueState state = DialogueStates[stateIdx]
    state_CurrentTopicIndex = -1
    
    Float bestWeight = -1.0
    Int bestIdx = -1
    
    Int i = 0
    while i < state_AvailableTopics.Length
        DialogueTopic topic = state_AvailableTopics[i]
        Float currentTime = Utility.GetCurrentRealTime()
        
        if currentTime - topic_LastUsedTime >= topic_CooldownSeconds
            Float roll = Utility.RandomFloat(0.0, topic_SocialWeight)
            if roll > bestWeight
                bestWeight = roll
                bestIdx = i
            EndIf
        EndIf
        i += 1
    EndWhile
    
    if bestIdx >= 0
        state_CurrentTopicIndex = bestIdx
        DialogueTopic chosen = state_AvailableTopics[bestIdx]
        chosen_LastUsedTime = Utility.GetCurrentRealTime()
        state_AvailableTopics[bestIdx] = chosen
        RealisticAI_DebugLogger.Log("Dialogue: " + actor.GetName() + " initiating " + chosen_TopicName + " with " + target.GetName())
    EndIf
    
    DialogueStates[stateIdx] = state
EndFunction

Function OnDialogueStart(Actor actor, Actor target)
    RealisticAI_DebugLogger.Log("Dialogue: Started between " + actor.GetName() + " and " + target.GetName())
EndFunction

Int Function FindStateIndex(Actor actor)
    Int i = 0
    while i < DialogueStates.Length
        if ActorDialogueState_ActorRef[i] == actor
            return i
        EndIf
        i += 1
    EndWhile
    return -1
EndFunction
