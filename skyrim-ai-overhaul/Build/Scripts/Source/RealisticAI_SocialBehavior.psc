Scriptname RealisticAI_SocialBehavior extends Form

Actor[] SocialInteraction_Initiator

Actor[] SocialInteraction_Target

String[] SocialInteraction_InteractionType

Float[] SocialInteraction_StartTime

Float[] SocialInteraction_Duration

Vector3[] SocialInteraction_Location

Bool[] SocialInteraction_bCompleted
Float MinSocialDistance = 100.0
Float MaxSocialDistance = 500.0
Float InteractionCooldown = 120.0
Float DefaultInteractionDuration = 30.0

Function InitiateInteraction(Actor initiator, Actor target, String interactionType)
    if initiator == None || target == None
        return
    EndIf
    
    if HasActiveInteraction(initiator) || HasActiveInteraction(target)
        return
    EndIf
    
    Actor interaction_Initiator
    
    Actor interaction_Target
    
    String interaction_InteractionType
    
    Float interaction_StartTime
    
    Float interaction_Duration
    
    Vector3 interaction_Location
    
    Bool interaction_bCompleted
    interaction_Initiator = initiator
    interaction_Target = target
    interaction_InteractionType = interactionType
    interaction_StartTime = Utility.GetCurrentRealTime()
    interaction_Duration = DefaultInteractionDuration
    interaction_Location = GetMidpoint(initiator.GetPosition(), target.GetPosition())
    interaction_bCompleted = False
    ActiveInteractions.Add(interaction)
    
    RealisticAI_DebugLogger.Log("SocialBehavior: " + initiator.GetName() + " started " + interactionType + " with " + target.GetName())
EndFunction

Function UpdateInteractions()
    Int i = ActiveInteractions.Length - 1
    while i >= 0
        SocialInteraction interaction = ActiveInteractions[i]
        Float currentTime = Utility.GetCurrentRealTime()
        
        if currentTime - interaction_StartTime > interaction_Duration
            interaction_bCompleted = True
            ActiveInteractions.Remove(i)
            RealisticAI_DebugLogger.Log("SocialBehavior: Interaction ended between " + interaction_Initiator.GetName() + " and " + interaction_Target.GetName())
        ElseIf interaction_Initiator == None || interaction_Target == None || !interaction_Initiator.IsValid() || !interaction_Target.IsValid()
            ActiveInteractions.Remove(i)
        ElseIf interaction_Initiator.IsInCombat() || interaction_Target.IsInCombat()
            ActiveInteractions.Remove(i)
        EndIf
        i -= 1
    EndWhile
EndFunction

Bool Function HasActiveInteraction(Actor actor) Global
    Int i = 0
    while i < ActiveInteractions.Length
        if SocialInteraction_Initiator[i] == actor || SocialInteraction_Target[i] == actor
            return True
        EndIf
        i += 1
    EndWhile
    return False
EndFunction

Function FindSocialTargets(Actor actor)
    if actor == None || !actor.IsValid() || actor.IsInCombat() || HasActiveInteraction(actor)
        return
    EndIf
    
    Actor[] nearby = actor.GetActorsInRadius(MaxSocialDistance)
    Int i = 0
    while i < nearby.Length
        Actor target = nearby[i]
        if target != actor && target.IsValid() && !target.IsDead() && !target.IsInCombat()
            Float distance = actor.GetDistance(target)
            if distance >= MinSocialDistance
                if RelationshipManager.GetInstance() != None
                    Float rel = RelationshipManager.GetInstance().GetRelationshipStrength(actor, target)
                    if rel > 20.0
                        InitiateInteraction(actor, target, "Socialize")
                        i = nearby.Length
                    EndIf
                Else
                    InitiateInteraction(actor, target, "Socialize")
                    i = nearby.Length
                EndIf
            EndIf
        EndIf
        i += 1
    EndWhile
EndFunction

Vector3 Function GetMidpoint(Vector3 a, Vector3 b) Global
    Vector3 mid
    mid.x = (a.x + b.x) / 2.0
    mid.y = (a.y + b.y) / 2.0
    mid.z = (a.z + b.z) / 2.0
    return mid
EndFunction

Int Function GetActiveInteractionCount() Global
    return ActiveInteractions.Length
EndFunction
