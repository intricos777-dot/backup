Scriptname RealisticAI_SocialBehavior extends Form

import DebugLogger
import MathUtils

Struct SocialInteraction
    Actor Initiator
    Actor Target
    String InteractionType
    Float StartTime
    Float Duration
    Vector3 Location
    Bool bCompleted
EndStruct

Array<SocialInteraction> ActiveInteractions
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
    
    SocialInteraction interaction
    interaction.Initiator = initiator
    interaction.Target = target
    interaction.InteractionType = interactionType
    interaction.StartTime = Utility.GetCurrentRealTime()
    interaction.Duration = DefaultInteractionDuration
    interaction.Location = GetMidpoint(initiator.GetPosition(), target.GetPosition())
    interaction.bCompleted = False
    ActiveInteractions.Add(interaction)
    
    DebugLogger.Log("SocialBehavior: " + initiator.GetName() + " started " + interactionType + " with " + target.GetName())
EndFunction

Function UpdateInteractions()
    Int i = ActiveInteractions.Length - 1
    while i >= 0
        SocialInteraction interaction = ActiveInteractions[i]
        Float currentTime = Utility.GetCurrentRealTime()
        
        if currentTime - interaction.StartTime > interaction.Duration
            interaction.bCompleted = True
            ActiveInteractions.Remove(i)
            DebugLogger.Log("SocialBehavior: Interaction ended between " + interaction.Initiator.GetName() + " and " + interaction.Target.GetName())
        ElseIf interaction.Initiator == None || interaction.Target == None || !interaction.Initiator.IsValid() || !interaction.Target.IsValid()
            ActiveInteractions.Remove(i)
        ElseIf interaction.Initiator.IsInCombat() || interaction.Target.IsInCombat()
            ActiveInteractions.Remove(i)
        EndIf
        i -= 1
    EndWhile
EndFunction

Bool Function HasActiveInteraction(Actor actor) Global
    Int i = 0
    while i < ActiveInteractions.Length
        if ActiveInteractions[i].Initiator == actor || ActiveInteractions[i].Target == actor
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
