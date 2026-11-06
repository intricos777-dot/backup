// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
#include "obse_plugin.h"
#include <stdio.h>
#include <string.h>

PluginInfo g_pluginInfo = { 0 };
OBSEInterface g_obseInterface = { 0 };

static bool g_initialized = false;
static int g_managedActors = 0;
static float g_aiUpdateInterval = 5.0f;

static const char* DIVINE_COMMANDS[] = {
    "DDSetAIDifficulty",
    "DDGetAIDifficulty",
    "DDSetActorPriority",
    "DDGetActorPriority",
    "DDToggleDebug",
    "DDForceUpdate",
    "DDResetActor",
    "DDBroadcastMessage",
    "DDGetPluginVersion",
};

typedef struct ActorOverride {
    unsigned int refId;
    int priority;
    float aggressionMult;
    float confidenceMult;
    float perceptionMult;
    bool debugMode;
    bool overrideActive;
} ActorOverride;

static ActorOverride g_overrides[256];
static int g_overrideCount = 0;
static bool g_debugMode = false;
static float g_globalDifficulty = 1.0f;

void InitializePlugin()
{
    if (g_initialized) return;
    g_initialized = true;
    memset(g_overrides, 0, sizeof(g_overrides));

    if (g_debugMode)
    {
        FILE* log = fopen("DivineDirector.log", "a");
        if (log)
        {
            fprintf(log, "[DivineDirector] Plugin initialized. Version: 1.0.0\n");
            fclose(log);
        }
    }
}

void HandleLoad()
{
    if (g_debugMode)
    {
        FILE* log = fopen("DivineDirector.log", "a");
        if (log)
        {
            fprintf(log, "[DivineDirector] Game load detected\n");
            fclose(log);
        }
    }
}

void HandlePostLoad()
{
    g_initialized = false;
    InitializePlugin();
}

void HandleShutdown()
{
    if (g_debugMode)
    {
        FILE* log = fopen("DivineDirector.log", "a");
        if (log)
        {
            fprintf(log, "[DivineDirector] Plugin shutting down\n");
            fclose(log);
        }
    }
    g_initialized = false;
}

void HandleSaveGame()
{
    if (g_debugMode)
    {
        FILE* log = fopen("DivineDirector.log", "a");
        if (log)
        {
            fprintf(log, "[DivineDirector] Save game event\n");
            fclose(log);
        }
    }
}

void HandleLoadGame()
{
    if (g_debugMode)
    {
        FILE* log = fopen("DivineDirector.log", "a");
        if (log)
        {
            fprintf(log, "[DivineDirector] Load game event\n");
            fclose(log);
        }
    }
}

void RegisterActorOverride(unsigned int refId, int priority)
{
    if (g_overrideCount >= 256) return;

    for (int i = 0; i < g_overrideCount; i++)
    {
        if (g_overrides[i].refId == refId)
        {
            g_overrides[i].priority = priority;
            return;
        }
    }

    g_overrides[g_overrideCount].refId = refId;
    g_overrides[g_overrideCount].priority = priority;
    g_overrides[g_overrideCount].aggressionMult = 1.0f;
    g_overrides[g_overrideCount].confidenceMult = 1.0f;
    g_overrides[g_overrideCount].perceptionMult = 1.0f;
    g_overrides[g_overrideCount].debugMode = false;
    g_overrides[g_overrideCount].overrideActive = true;
    g_overrideCount++;

    if (g_debugMode)
    {
        FILE* log = fopen("DivineDirector.log", "a");
        if (log)
        {
            fprintf(log, "[DivineDirector] Registered actor override: ref=0x%08X, priority=%d\n", refId, priority);
            fclose(log);
        }
    }
}

void RemoveActorOverride(unsigned int refId)
{
    for (int i = 0; i < g_overrideCount; i++)
    {
        if (g_overrides[i].refId == refId)
        {
            g_overrides[i] = g_overrides[g_overrideCount - 1];
            g_overrideCount--;
            return;
        }
    }
}

ActorOverride* FindActorOverride(unsigned int refId)
{
    for (int i = 0; i < g_overrideCount; i++)
    {
        if (g_overrides[i].refId == refId)
        {
            return &g_overrides[i];
        }
    }
    return NULL;
}

void SetGlobalDifficulty(float difficulty)
{
    g_globalDifficulty = difficulty;
    if (g_debugMode)
    {
        FILE* log = fopen("DivineDirector.log", "a");
        if (log)
        {
            fprintf(log, "[DivineDirector] Global difficulty set to: %.2f\n", difficulty);
            fclose(log);
        }
    }
}

float GetGlobalDifficulty()
{
    return g_globalDifficulty;
}

void SetDebugMode(bool enabled)
{
    g_debugMode = enabled;
}

bool GetDebugMode()
{
    return g_debugMode;
}
