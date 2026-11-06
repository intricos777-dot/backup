Scriptname RealisticAI_DialogueManager extends Form

import DebugLogger
import MathUtils

DialogueManager Property Instance Auto Hidden

Struct DialogueTopic
    String TopicName
    Float
    Float SocialWeight
    String Category
    Array<String> Keywords
    Array<String> ResponseLines
    Bool bRequiresRelationship
    Float MinRelationship
    Int CooldownSeconds
    Float LastUsedTime
EndStruct

Struct ActorDialogueState
    Actor ActorRef
    Actor CurrentTarget
    Array<DialogueTopic> AvailableTopics
    Int CurrentTopicIndex
    Float LastDialogueTime
    Float DialogueCooldown
    Bool bInDialogue
EndStruct

Array<ActorDialogueState> DialogueStates
Float BaseDialogueChance = 0.05
Float DialogueRadius = 800.0
Float MinDialogueInterval = 30.0

Function DialogueManager GetInstance() Global
    if Instance == None
        Instance = DialogueManager.CreateInstance()
    EndIf
    return Instance
EndFunction

Function InitializeActor(Actor actor)
    if actor == None || !actor.IsValid()
        return
    EndIf
    
    ActorDialogueState state
    state.ActorRef = actor
    state.LastDialogueTime = 0.0
    state.DialogueCooldown = MinDialogueInterval
    state.bInDialogue = False
    state.AvailableTopics = GenerateTopicsForActor(actor)
    DialogueStates.Add(state)
EndFunction

Array<DialogueTopic> Function GenerateTopicsForActor(Actor actor)
    Array<DialogueTopic> topics = new Array<DialogueTopic>
    
    DialogueTopic greeting
    greeting.TopicName = "Greeting"
    greeting.SocialWeight = 100.0
    greeting.Category = "Social"
    greeting.CooldownSeconds = 60
    topics.Add(greeting)
    
    DialogueTopic weather
    weather.TopicName = "Weather"
    weather.SocialWeight = 30.0
    weather.Category = "SmallTalk"
    weather.CooldownSeconds = 300
    topics.Add(weather)
    
    DialogueTopic localNews
    localNews.TopicName = "LocalNews"
    localNews.SocialWeight = 50.0
    localNews.Category = "Information"
    localNews.CooldownSeconds = 600
    topics.Add(localNews)
    
    DialogueTopic trade
    trade.TopicName = "Trade"
    trade.SocialWeight = 40.0
    trade.Category = "Economy"
    trade.CooldownSeconds = 120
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
    
    if currentTime - state.LastDialogueTime < state.DialogueCooldown
        DialogueStates[stateIdx] = state
        return
    EndIf
    
    Actor[] nearby = actor.GetActorsInRadius(DialogueRadius)
    Int i = 0
    while i < nearby.Length
        Actor target = nearby[i]
        if target != actor && target.IsValid() && !target.IsDead() && !target.IsInCombat()
            if ShouldInitiateDialogue(actor, target, stateIdx)
                state.CurrentTarget = target
                state.LastDialogueTime = currentTime
                state.bInDialogue = True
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
    state.CurrentTopicIndex = -1
    
    Float bestWeight = -1.0
    Int bestIdx = -1
    
    Int i = 0
    while i < state.AvailableTopics.Length
        DialogueTopic topic = state.AvailableTopics[i]
        Float currentTime = Utility.GetCurrentRealTime()
        
        if currentTime - topic.LastUsedTime >= topic.CooldownSeconds
            Float roll = Utility.RandomFloat(0.0, topic.SocialWeight)
            if roll > bestWeight
                bestWeight = roll
                bestIdx = i
            EndIf
        EndIf
        i += 1
    EndWhile
    
    if bestIdx >= 0
        state.CurrentTopicIndex = bestIdx
        DialogueTopic chosen = state.AvailableTopics[bestIdx]
        chosen.LastUsedTime = Utility.GetCurrentRealTime()
        state.AvailableTopics[bestIdx] = chosen
        DebugLogger.Log("Dialogue: " + actor.GetName() + " initiating " + chosen.TopicName + " with " + target.GetName())
    EndIf
    
    DialogueStates[stateIdx] = state
EndFunction

Function OnDialogueStart(Actor actor, Actor target)
    DebugLogger.Log("Dialogue: Started between " + actor.GetName() + " and " + target.GetName())
EndFunction

Int Function FindStateIndex(Actor actor)
    Int i = 0
    while i < DialogueStates.Length
        if DialogueStates[i].ActorRef == actor
            return i
        EndIf
        i += 1
    EndWhile
    return -1
EndFunction
