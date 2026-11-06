// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
#pragma once

#ifndef _OBSE_GAME_OBJECTS_H_
#define _OBSE_GAME_OBJECTS_H_

#include "obse_common.h"

class TESForm {
public:
    UInt32 formID;
    UInt32 formType;
    UInt32 flags;
    char* editorID;
};

class TESObjectREFR : public TESForm {
public:
    float posX, posY, posZ;
    float rotX, rotY, rotZ;
    TESForm* baseForm;
    UInt32 refFlags;
};

class Actor : public TESObjectREFR {
public:
    UInt32 actorFlags;
    UInt32 actorFlags2;
    float health;
    float magicka;
    float fatigue;
    UInt32 currentAI;
    void* aiProcess;
};

class PlayerCharacter : public Actor {
public:
    static PlayerCharacter* GetSingleton();
};

class TESWorldSpace : public TESForm {
public:
    char* name;
    UInt32 flags;
    float defaultLandHeight;
    UInt32 parentWorld;
};

class TESCell : public TESForm {
public:
    TESWorldSpace* worldSpace;
    SInt32 gridX, gridY;
    UInt32 cellFlags;
    TESObjectREFR** objectList;
    UInt32 numObjects;
};

class TESQuest : public TESForm {
public:
    UInt32 questFlags;
    UInt32 priority;
    UInt32 currentStage;
    UInt32* stages;
    UInt32 numStages;
};

class Script : public TESForm {
public:
    UInt32 numRefs;
    UInt32* refList;
    UInt32 numScriptData;
    UInt8* scriptData;
    UInt32 scriptDataLen;
    UInt32 variableCount;
    UInt32* variableList;
    UInt32 opcodeBase;
    
    bool Compile(void* output);
    void* GetScriptData();
    bool SetScriptData(void* data, UInt32 len);
};

class TESGlobal : public TESForm {
public:
    float value;
    UInt32 flags;
};

class TESClass : public TESForm {
public:
    char* name;
    UInt32 flags;
    UInt32 skills[7];
    UInt32 attributes[8];
};

class TESRace : public TESForm {
public:
    char* name;
    UInt32 flags;
    UInt32 skillBonuses[7];
};

class BGSListForm : public TESForm {
public:
    TESForm** forms;
    UInt32 count;
};

class BGSTopic : public TESForm {
public:
    char* name;
    UInt32 type;
    UInt32 flags;
};

class TESPackage : public TESForm {
public:
    UInt32 packageType;
    UInt32 flags;
    UInt32 location;
    UInt32 target;
    UInt32 schedule;
    UInt32 duration;
    UInt32 flags2;
    float targetRadius;
    UInt32* procedures;
    UInt32 numProcedures;
};

class AIProcess {
public:
    UInt32 unk00;
    UInt32 currentPackage;
    UInt32 packageList;
    UInt32 packageCount;
    TESPackage** packages;
};

class NiPoint3 {
public:
    float x, y, z;
};

class NiNode {
public:
    void* vtbl;
    char* name;
    NiNode* parent;
    UInt32 flags;
    NiPoint3 translation;
    NiPoint3 rotation;
    float scale;
    UInt32 childCount;
    NiNode** children;
};

class TESObjectCELL : public TESForm {
public:
    TESWorldSpace* worldSpace;
    SInt32 gridX, gridY;
    UInt32 flags;
    TESObjectREFR** objectList;
    UInt32 numObjects;
    UInt32 unkCount;
    void* unkList;
};

struct ScriptEventList {
    UInt32 eventMask;
    struct Event* eventList;
};

struct Event {
    UInt32 eventType;
    UInt32 formID;
    UInt32 arg1;
    UInt32 arg2;
    float arg3;
    float arg4;
    Script* script;
    Event* next;
};

#define kFormType_Actor 0x00
#define kFormType_Cell 0x01
#define kFormType_WorldSpace 0x02
#define kFormType_Quest 0x03
#define kFormType_Script 0x04
#define kFormType_Global 0x05
#define kFormType_Class 0x06
#define kFormType_Race 0x07
#define kFormType_Package 0x08
#define kFormType_Topic 0x09
#define kFormType_List 0x0A

#endif