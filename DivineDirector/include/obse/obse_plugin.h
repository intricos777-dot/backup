// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
#pragma once

#ifndef _OBSE_PLUGIN_H_
#define _OBSE_PLUGIN_H_

#include "obse_common.h"

#define OBSE_PLUGIN_VERSION 1

typedef struct PluginInfo {
    UInt32 infoVersion;
    const char* name;
    UInt32 version;
} PluginInfo;

#define PLUGIN_INFO_VERSION 1

typedef struct OBSEInterface {
    UInt32 obseVersion;
    UInt32 oblivionVersion;
    UInt32 isEditor;
    void (*RegisterCommand)(const char* name, void* execute, void* eval, bool evalOnConsole);
    void (*SetOpcodeBase)(UInt32 opcodeBase);
    void* (*QueryInterface)(UInt32 id);
    PluginInfo* (*GetPluginInfo)(const char* name);
    void (*SetOpcodeBase2)(UInt32 opcodeBase);
} OBSEInterface;

typedef struct OBSEScriptInterface {
    UInt32 version;
    void* (*GetScriptData)(UInt32 scriptRefID);
    bool (*SetScriptData)(UInt32 scriptRefID, void* data, UInt32 dataSize);
    UInt32 (*GetScriptVar)(UInt32 scriptRefID, UInt32 varIdx);
    bool (*SetScriptVar)(UInt32 scriptRefID, UInt32 varIdx, UInt32 value);
    void* reserved[10];
} OBSEScriptInterface;

typedef struct OBSESerializationInterface {
    UInt32 version;
    bool (*SetUniqueID)(UInt32 pluginID, UInt32 uniqueID);
    bool (*OpenRecord)(UInt32 type, UInt32 version);
    bool (*WriteRecord)(const void* buf, UInt32 size);
    bool (*CloseRecord)();
    bool (*OpenRecordEx)(UInt32 type, UInt32 version, UInt32 length);
    bool (*WriteRecordEx)(const void* buf, UInt32 size);
    bool (*ReadRecord)(UInt32* type, UInt32* version, UInt32* length);
    bool (*ReadRecordData)(void* buf, UInt32 size);
    bool (*ResolveRefID)(UInt32 refID, UInt32* outRefID);
    bool (*ResolveFormID)(UInt32 formID, UInt32* outFormID);
    void* reserved[10];
} OBSESerializationInterface;

typedef struct OBSEArrayInterface {
    UInt32 version;
    void* (*CreateArray)(bool isMap, void* data);
    void (*SetElement)(void* arr, const char* key, void* value);
    void* (*GetElement)(void* arr, const char* key);
    void* (*GetElementByIdx)(void* arr, UInt32 idx);
    UInt32 (*GetSize)(void* arr);
    void* (*GetKeys)(void* arr);
    void* (*GetValues)(void* arr);
    void (*EraseElement)(void* arr, const char* key);
    void* (*FindKey)(void* arr, void* value);
    void* reserved[10];
} OBSEArrayInterface;

typedef struct OBSEStringInterface {
    UInt32 version;
    void* (*Create)(const char* str);
    void* (*CreateFromBytes)(const char* bytes, UInt32 len);
    const char* (*Get)(void* str);
    UInt32 (*GetLength)(void* str);
    void (*Set)(void* str, const char* newStr);
    void (*Append)(void* str, const char* append);
    void (*AppendBytes)(void* str, const char* bytes, UInt32 len);
    void* reserved[10];
} OBSEStringInterface;

typedef struct OBSEMessagingInterface {
    UInt32 version;
    bool (*RegisterListener)(void* plugin, const char* dispatcher, void (*callback)(void* plugin, UInt32 messageType, void* data, UInt32 dataLen, void* userData));
    bool (*Dispatch)(void* plugin, UInt32 messageType, void* data, UInt32 dataLen, const char* dispatcher);
    void* reserved[10];
} OBSEMessagingInterface;

#define OBSE_INTERFACE_VERSION 1
#define OBSE_SCRIPT_INTERFACE_VERSION 1
#define OBSE_SERIALIZATION_INTERFACE_VERSION 1
#define OBSE_ARRAY_INTERFACE_VERSION 1
#define OBSE_STRING_INTERFACE_VERSION 1
#define OBSE_MESSAGING_INTERFACE_VERSION 1

#define OBSE_INTERFACE_ID 'OBSI'
#define OBSE_SCRIPT_INTERFACE_ID 'OBSS'
#define OBSE_SERIALIZATION_INTERFACE_ID 'OBSE'
#define OBSE_ARRAY_INTERFACE_ID 'OBAR'
#define OBSE_STRING_INTERFACE_ID 'OBST'
#define OBSE_MESSAGING_INTERFACE_ID 'OBME'

typedef struct OBSEPluginInterface {
    UInt32 version;
    const char* name;
    UInt32 versionMajor;
    UInt32 versionMinor;
    UInt32 versionBeta;
    void (*Init)(const OBSEInterface* obse);
    void (*Load)(void);
    void (*PostLoad)(void);
    void (*Shutdown)(void);
    void (*PreSave)(void);
    void (*PostSave)(void);
    void (*PreLoad)(void);
    void (*PostLoadGame)(void);
    void (*PreLoadGame)(void);
    void (*SaveGame)(void);
    void (*LoadGame)(void);
    void* reserved[10];
} OBSEPluginInterface;

#endif