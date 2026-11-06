Scriptname RealisticAI_GroupCoordination extends Form

Actor[] CombatGroup_Leader

Actor[] CombatGroup_Members

GroupFormation[] CombatGroup_Formation

Actor[] CombatGroup_CurrentTarget

Vector3[] CombatGroup_RallyPoint

Bool[] CombatGroup_bInFormation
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
    Actor[] members = new Actor[]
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
        Actor group_Leader
        Array<Actor> group_Members
        GroupFormation group_Formation
        Actor group_CurrentTarget
        Vector3 group_RallyPoint
        Bool group_bInFormation
        group_Leader = leader
        group_Members = members
        group_CurrentTarget = leader.GetCombatTarget()
        group_RallyPoint = leader.GetPosition()
        group_bInFormation = True
        group_Formation = SelectFormation(members.Length)
        ActiveGroups.Add(group)
        RealisticAI_DebugLogger.Log("GroupCoordination: Formed group with " + members.Length + " members, leader " + leader.GetName())
    EndIf
EndFunction

Bool Function IsCompatibleGroupMember(Actor leader, Actor candidate) Global
    if candidate.IsInCombat()
        return True
    EndIf
    Float distance = leader.GetDistance(candidate)
    return distance < GroupFormRadius
EndFunction

Form Function SelectFormation(Int memberCount)
    String formation_Name
    Float formation_Spread
    Float formation_Depth
    Bool formation_bRequiresLeader
    if memberCount <= 2
        formation_Name = "Pair"
        formation_Spread = 200.0
        formation_Depth = 100.0
    ElseIf memberCount <= 4
        formation_Name = "Squad"
        formation_Spread = 400.0
        formation_Depth = 200.0
    Else
        formation_Name = "Company"
        formation_Spread = 600.0
        formation_Depth = 400.0
    EndIf
    formation_bRequiresLeader = True
    return formation
EndFunction

Function UpdateGroup(Actor actor)
    Int groupIdx = FindGroupByMember(actor)
    if groupIdx < 0
        return
    EndIf
    
    CombatGroup group = ActiveGroups[groupIdx]
    Actor target = actor.GetCombatTarget()
    
    if target != None && target != group_CurrentTarget
        group_CurrentTarget = target
    EndIf
    
    if group_Leader == actor
        MaintainFormation(group)
    EndIf
    
    ActiveGroups[groupIdx] = group
EndFunction

Function MaintainFormation(CombatGroup group)
    if group_CurrentTarget == None
        return
    EndIf
    
    Vector3 targetPos = group_CurrentTarget.GetPosition()
    Int i = 0
    while i < group_Members.Length
        Actor member = group_Members[i]
        if member != group_Leader && member.IsValid() && !member.IsDead()
            Float offsetX = Math.Cos(i * 60.0) * group.Formation_Spread
            Float offsetY = Math.Sin(i * 60.0) * group.Formation_Depth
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
        if CombatGroup_Leader[i] == leader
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
        while j < CombatGroup_Members[i].Length
            if CombatGroup_Members[i][j] == member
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
        RealisticAI_DebugLogger.Log("GroupCoordination: Disbanding group led by " + leader.GetName())
        ActiveGroups.Remove(idx)
    EndIf
EndFunction

Function RemoveFromGroup(Actor member)
    Int gIdx = FindGroupByMember(member)
    if gIdx >= 0
        CombatGroup group = ActiveGroups[gIdx]
        Int mIdx = 0
        while mIdx < group_Members.Length
            if group_Members[mIdx] == member
                group_Members.Remove(mIdx)
                mIdx = group_Members.Length
            EndIf
            mIdx += 1
        EndWhile
        if group_Members.Length <= 1
            ActiveGroups.Remove(gIdx)
        Else
            ActiveGroups[gIdx] = group
        EndIf
    EndIf
EndFunction
