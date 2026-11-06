Scriptname RealisticAI_MathUtils extends Form

Float Function RandomFloat(Float min, Float max) Global
    return Utility.RandomFloat(min, max)
EndFunction

Int Function RandomInt(Int min, Int max) Global
    return Utility.RandomInt(min, max)
EndFunction

Float Function Clamp(Float value, Float min, Float max) Global
    if value < min
        return min
    ElseIf value > max
        return max
    EndIf
    return value
EndFunction

Float Function Lerp(Float a, Float b, Float t) Global
    return a + (b - a) * Clamp(t, 0.0, 1.0)
EndFunction

Float Function InverseLerp(Float a, Float b, Float value) Global
    if b - a == 0.0
        return 0.0
    EndIf
    return Clamp((value - a) / (b - a), 0.0, 1.0)
EndFunction

Float Function Distance2D(Float x1, Float y1, Float x2, Float y2) Global
    Float dx = x2 - x1
    Float dy = y2 - y1
    return Math.Sqrt(dx * dx + dy * dy)
EndFunction

Float Function Distance3D(Float x1, Float y1, Float z1, Float x2, Float y2, Float z2) Global
    Float dx = x2 - x1
    Float dy = y2 - y1
    Float dz = z2 - z1
    return Math.Sqrt(dx * dx + dy * dy + dz * dz)
EndFunction

Float Function AngleBetween(Float x1, Float y1, Float x2, Float y2) Global
    return Math.Atan2(y2 - y1, x2 - x1) * 180.0 / Math.PI
EndFunction

Vector3 Function GetFleePosition(Actor actor, Actor threat, Float distance) Global
    Float angle = AngleBetween(threat.GetPosition().x, threat.GetPosition().y, actor.GetPosition().x, actor.GetPosition().y)
    Float rad = angle * Math.PI / 180.0
    Float newX = actor.GetPosition().x + Math.Cos(rad) * distance
    Float newY = actor.GetPosition().y + Math.Sin(rad) * distance
    
    Vector3 pos
    pos.x = newX
    pos.y = newY
    pos.z = actor.GetPosition().z
    return pos
EndFunction

Float Function WeightedRandom(Array<Float> weights) Global
    Float total = 0.0
    Int i = 0
    while i < weights.Length
        total += weights[i]
        i += 1
    EndWhile
    
    Float roll = Utility.RandomFloat(0.0, total)
    Float cumulative = 0.0
    i = 0
    while i < weights.Length
        cumulative += weights[i]
        if roll <= cumulative
            return i
        EndIf
        i += 1
    EndWhile
    return weights.Length - 1
EndFunction

Float Function NormalizeAngle(Float angle) Global
    while angle < 0.0
        angle += 360.0
    EndWhile
    while angle >= 360.0
        angle -= 360.0
    EndWhile
    return angle
EndFunction

Bool Function InRange(Float value, Float min, Float max) Global
    return value >= min && value <= max
EndFunction

Float Function MapRange(Float value, Float fromMin, Float fromMax, Float toMin, Float toMax) Global
    Float t = InverseLerp(fromMin, fromMax, value)
    return Lerp(toMin, toMax, t)
EndFunction

Int Function Max(Int a, Int b) Global
    if a > b
        return a
    EndIf
    return b
EndFunction

Int Function Min(Int a, Int b) Global
    if a < b
        return a
    EndIf
    return b
EndFunction

Float Function FMax(Float a, Float b) Global
    if a > b
        return a
    EndIf
    return b
EndFunction

Float Function FMin(Float a, Float b) Global
    if a < b
        return a
    EndIf
    return b
EndFunction
