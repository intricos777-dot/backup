// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
#include "obse_plugin.h"
#include <stdio.h>
#include <string.h>
#include <stdlib.h>

extern void RegisterActorOverride(unsigned int refId, int priority);
extern void RemoveActorOverride(unsigned int refId);
extern void* FindActorOverride(unsigned int refId);
extern void SetGlobalDifficulty(float difficulty);
extern float GetGlobalDifficulty();
extern void SetDebugMode(bool enabled);
extern bool GetDebugMode();

typedef void (*CommandExecute)(OBSEInterface* obse, void* param);
typedef bool (*CommandEval)(OBSEInterface* obse, void* param);

static void Cmd_SetAIDifficulty(OBSEInterface* obse, void* param)
{
    float* args = (float*)param;
    if (args)
    {
        float difficulty = args[0];
        if (difficulty < 0.1f) difficulty = 0.1f;
        if (difficulty > 10.0f) difficulty = 10.0f;
        SetGlobalDifficulty(difficulty);
    }
}

static void Cmd_GetAIDifficulty(OBSEInterface* obse, void* param)
{
    float* result = (float*)param;
    if (result)
    {
        *result = GetGlobalDifficulty();
    }
}

static void Cmd_SetActorPriority(OBSEInterface* obse, void* param)
{
    unsigned int* args = (unsigned int*)param;
    if (args)
    {
        unsigned int refId = args[0];
        int priority = (int)args[1];
        if (priority < 0) priority = 0;
        if (priority > 100) priority = 100;
        RegisterActorOverride(refId, priority);
    }
}

static void Cmd_GetActorPriority(OBSEInterface* obse, void* param)
{
    unsigned int* args = (unsigned int*)param;
    if (args)
    {
        unsigned int refId = args[0];
        void* override = FindActorOverride(refId);
        int* result = (int*)(args + 1);
        if (override && result)
        {
            *result = *(int*)((char*)override + 4);
        }
    }
}

static void Cmd_ToggleDebug(OBSEInterface* obse, void* param)
{
    SetDebugMode(!GetDebugMode());
}

static void Cmd_ForceUpdate(OBSEInterface* obse, void* param)
{
    if (GetDebugMode())
    {
        FILE* log = fopen("DivineDirector.log", "a");
        if (log)
        {
            fprintf(log, "[DivineDirector] Force update triggered\n");
            fclose(log);
        }
    }
}

static void Cmd_ResetActor(OBSEInterface* obse, void* param)
{
    unsigned int* args = (unsigned int*)param;
    if (args)
    {
        unsigned int refId = args[0];
        RemoveActorOverride(refId);
    }
}

static void Cmd_BroadcastMessage(OBSEInterface* obse, void* param)
{
    char* message = (char*)param;
    if (message && GetDebugMode())
    {
        FILE* log = fopen("DivineDirector.log", "a");
        if (log)
        {
            fprintf(log, "[DivineDirector] Broadcast: %s\n", message);
            fclose(log);
        }
    }
}

static void Cmd_GetPluginVersion(OBSEInterface* obse, void* param)
{
    int* result = (int*)param;
    if (result)
    {
        *result = 100;
    }
}

struct CommandEntry {
    const char* name;
    CommandExecute execute;
    CommandEval eval;
    bool evalOnConsole;
};

static CommandEntry g_commands[] = {
    { "DDSetAIDifficulty", Cmd_SetAIDifficulty, NULL, false },
    { "DDGetAIDifficulty", Cmd_GetAIDifficulty, NULL, false },
    { "DDSetActorPriority", Cmd_SetActorPriority, NULL, false },
    { "DDGetActorPriority", Cmd_GetActorPriority, NULL, false },
    { "DDToggleDebug", Cmd_ToggleDebug, NULL, false },
    { "DDForceUpdate", Cmd_ForceUpdate, NULL, false },
    { "DDResetActor", Cmd_ResetActor, NULL, false },
    { "DDBroadcastMessage", Cmd_BroadcastMessage, NULL, false },
    { "DDGetPluginVersion", Cmd_GetPluginVersion, NULL, false },
    { NULL, NULL, NULL, false },
};

bool RegisterCommands(OBSEInterface* obse)
{
    if (!obse) return false;

    for (int i = 0; g_commands[i].name != NULL; i++)
    {
        obse->RegisterCommand(
            g_commands[i].name,
            (void*)g_commands[i].execute,
            (void*)g_commands[i].eval,
            g_commands[i].evalOnConsole
        );
    }

    return true;
}
