Scriptname RealisticAI_GroupCoordination extends Form

import DebugLogger
import MathUtils

Struct GroupFormation
    String Name
    Float Spread
    Float Depth
    Bool bRequiresLeader
EndStruct

Struct CombatGroup
    Actor Leader
    Array<Actor> Members
    GroupFormation Formation
    Actor CurrentTarget
    Vector3 RallyPoint
    Bool bInFormation
EndStruct

Array<CombatGroup> ActiveGroups
Float GroupFormRadius = 1000.0
Int MaxGroupSize = 8
Float FormationStrictness = 0.5

Function FormGroup(Actor leader)
    if leader == None || !leader.IsValid()
        return
    EndIf
    
    Int existingIdx = FindGroupByLeader(leader)
    if existingIdx >= 0
        return
    EndIf
    
    Actor[] nearby = leader.GetActorsInRadius(GroupFormRadius)
    Array<Actor> members = new Array<Actor>
    members.Add(leader)
    
    Int i = 0
    while i < nearby.Length && members.Length < MaxGroupSize
        Actor other = nearby[i]
        if other != leader && other.IsValid() && !other.IsDead() && other.GetFactionRank(leader.GetFaction()) >= 0
            if IsCompatibleGroupMember(leader, other)
                members.Add(other)
            EndIf
        EndIf
        i += 1
    EndWhile
    
    if members.Length >= 2
        CombatGroup group
        group.Leader = leader
        group.Members = members
        group.CurrentTarget = leader.GetCombatTarget()
        group.RallyPoint = leader.GetPosition()
        group.bInFormation = True
        group.Formation = SelectFormation(members.Length)
        ActiveGroups.Add(group)
        DebugLogger.Log("GroupCoordination: Formed group with " + members.Length + " members, leader " + leader.GetName())
    EndIf
EndFunction

Bool Function IsCompatibleGroupMember(Actor leader, Actor candidate) Global
    if candidate.IsInCombat()
        return True
    EndIf
    Float distance = leader.GetDistance(candidate)
    return distance < GroupFormRadius
EndFunction

GroupFormation Function SelectFormation(Int memberCount)
    GroupFormation formation
    if memberCount <= 2
        formation.Name = "Pair"
        formation.Spread = 200.0
        formation.Depth = 100.0
    ElseIf memberCount <= 4
        formation.Name = "Squad"
        formation.Spread = 400.0
        formation.Depth = 200.0
    Else
        formation.Name = "Company"
        formation.Spread = 600.0
        formation.Depth = 400.0
    EndIf
    formation.bRequiresLeader = True
    return formation
EndFunction

Function UpdateGroup(Actor actor)
    Int groupIdx = FindGroupByMember(actor)
    if groupIdx < 0
        return
    EndIf
    
    CombatGroup group = ActiveGroups[groupIdx]
    Actor target = actor.GetCombatTarget()
    
    if target != None && target != group.CurrentTarget
        group.CurrentTarget = target
    EndIf
    
    if group.Leader == actor
        MaintainFormation(group)
    EndIf
    
    ActiveGroups[groupIdx] = group
EndFunction

Function MaintainFormation(CombatGroup group)
    if group.CurrentTarget == None
        return
    EndIf
    
    Vector3 targetPos = group.CurrentTarget.GetPosition()
    Int i = 0
    while i < group.Members.Length
        Actor member = group.Members[i]
        if member != group.Leader && member.IsValid() && !member.IsDead()
            Float offsetX = Math.Cos(i * 60.0) * group.Formation.Spread
            Float offsetY = Math.Sin(i * 60.0) * group.Formation.Depth
            Vector3 formationPos
            formationPos.x = targetPos.x + offsetX
            formationPos.y = targetPos.y + offsetY
            formationPos.z = targetPos.z
            member.MoveTo(formationPos)
        EndIf
        i += 1
    EndWhile
EndFunction

Int Function FindGroupByLeader(Actor leader) Global
    Int i = 0
    while i < ActiveGroups.Length
        if ActiveGroups[i].Leader == leader
            return i
        EndIf
        i += 1
    EndWhile
    return -1
EndFunction

Int Function FindGroupByMember(Actor member) Global
    Int i = 0
    while i < ActiveGroups.Length
        Int j = 0
        while j < ActiveGroups[i].Members.Length
            if ActiveGroups[i].Members[j] == member
                return i
            EndIf
            j += 1
        EndWhile
        i += 1
    EndWhile
    return -1
EndFunction

Function DisbandGroup(Actor leader)
    Int idx = FindGroupByLeader(leader)
    if idx >= 0
        DebugLogger.Log("GroupCoordination: Disbanding group led by " + leader.GetName())
        ActiveGroups.Remove(idx)
    EndIf
EndFunction

Function RemoveFromGroup(Actor member)
    Int gIdx = FindGroupByMember(member)
    if gIdx >= 0
        CombatGroup group = ActiveGroups[gIdx]
        Int mIdx = 0
        while mIdx < group.Members.Length
            if group.Members[mIdx] == member
                group.Members.Remove(mIdx)
                mIdx = group.Members.Length
            EndIf
            mIdx += 1
        EndWhile
        if group.Members.Length <= 1
            ActiveGroups.Remove(gIdx)
        Else
            ActiveGroups[gIdx] = group
        EndIf
    EndIf
EndFunction
