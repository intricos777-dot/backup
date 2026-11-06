Scriptname RealisticAI_ArrayUtils extends Form

Function AddUnique(Var[] arr, Var item) Global
    if arr == None
        return
    EndIf
    if !Contains(arr, item)
        arr.Add(item)
    EndIf
EndFunction

Function RemoveFirst(Var[] arr, Var item) Global
    if arr == None
        return
    EndIf
    Int index = Find(arr, item)
    if index >= 0
        arr.Remove(index)
    EndIf
EndFunction

Function RemoveAll(Var[] arr, Var item) Global
    if arr == None
        return
    EndIf
    Int i = arr.Length - 1
    while i >= 0
        if arr[i] == item
            arr.Remove(i)
        EndIf
        i -= 1
    EndWhile
EndFunction

Int Function Find(Var[] arr, Var item) Global
    if arr == None
        return -1
    EndIf
    Int i = 0
    while i < arr.Length
        if arr[i] == item
            return i
        EndIf
        i += 1
    EndWhile
    return -1
EndFunction

Bool Function Contains(Var[] arr, Var item) Global
    return Find(arr, item) >= 0
EndFunction

Function Shuffle(Var[] arr) Global
    if arr == None || arr.Length < 2
        return
    EndIf
    Int i = arr.Length - 1
    while i > 0
        Int j = Utility.RandomInt(0, i)
        Var temp = arr[i]
        arr[i] = arr[j]
        arr[j] = temp
        i -= 1
    EndWhile
EndFunction

Var[] Function Slice(Var[] arr, Int start, Int length) Global
    if arr == None
        return new Var[]
    EndIf
    Int s = MaxI(start, 0)
    Int e = MinI(s + length, arr.Length)
    Var[] result = new Var[]
    Int i = s
    while i < e
        result.Add(arr[i])
        i += 1
    EndWhile
    return result
EndFunction

Var[] Function Concat(Var[] a, Var[] b) Global
    Var[] result = new Var[]
    if a != None
        Int i = 0
        while i < a.Length
            result.Add(a[i])
            i += 1
        EndWhile
    EndIf
    if b != None
        Int i = 0
        while i < b.Length
            result.Add(b[i])
            i += 1
        EndWhile
    EndIf
    return result
EndFunction

Function Sort(Float[] arr) Global
    if arr == None || arr.Length < 2
        return
    EndIf
    Int i = 0
    while i < arr.Length
        Int j = i + 1
        while j < arr.Length
            if arr[j] < arr[i]
                Float temp = arr[i]
                arr[i] = arr[j]
                arr[j] = temp
            EndIf
            j += 1
        EndWhile
        i += 1
    EndWhile
EndFunction

Int Function CountIf(Var[] arr, String propertyName, Var expectedValue) Global
    if arr == None
        return 0
    EndIf
    Int count = 0
    Int i = 0
    while i < arr.Length
        if arr[i] != None
            Var val = arr[i].GetPropertyValue(propertyName)
            if val == expectedValue
                count += 1
            EndIf
        EndIf
        i += 1
    EndWhile
    return count
EndFunction

Var[] Function Filter(Var[] arr, String propertyName, Var expectedValue) Global
    Var[] result = new Var[]
    if arr == None
        return result
    EndIf
    Int i = 0
    while i < arr.Length
        if arr[i] != None
            Var val = arr[i].GetPropertyValue(propertyName)
            if val == expectedValue
                result.Add(arr[i])
            EndIf
        EndIf
        i += 1
    EndWhile
    return result
EndFunction

Var Function FirstOrNone(Var[] arr) Global
    if arr != None && arr.Length > 0
        return arr[0]
    EndIf
    return None
EndFunction

Var Function LastOrNone(Var[] arr) Global
    if arr != None && arr.Length > 0
        return arr[arr.Length - 1]
    EndIf
    return None
EndFunction

Int Function MaxI(Int a, Int b) Global
    if a > b
        return a
    EndIf
    return b
EndFunction

Int Function MinI(Int a, Int b) Global
    if a < b
        return a
    EndIf
    return b
EndFunction
