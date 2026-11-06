// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
#include "obse_plugin.h"
#include <stdio.h>
#include <string.h>

extern PluginInfo g_pluginInfo;
extern OBSEInterface g_obseInterface;

extern bool RegisterCommands(OBSEInterface* obse);
extern void InitializePlugin();
extern void HandleLoad();
extern void HandlePostLoad();
extern void HandleShutdown();
extern void HandleSaveGame();
extern void HandleLoadGame();

static void MessageHandler(void* plugin, UInt32 messageType, void* data, UInt32 dataLen, void* userData)
{
    switch (messageType)
    {
    case 0:
        InitializePlugin();
        break;
    case 1:
        HandleLoad();
        break;
    case 2:
        HandlePostLoad();
        break;
    case 3:
        HandleShutdown();
        break;
    case 4:
        HandleSaveGame();
        break;
    case 5:
        HandleLoadGame();
        break;
    }
}

bool OBSEPlugin_Query(const OBSEInterface* obse, PluginInfo* info)
{
    info->infoVersion = PLUGIN_INFO_VERSION;
    info->name = "DivineDirector";
    info->version = 100;

    if (obse->obseVersion < OBSE_VERSION)
    {
        return false;
    }

    if (obse->oblivionVersion < MAKE_EXE_VERSION(1, 2, 0))
    {
        return false;
    }

    if (obse->isEditor)
    {
        return false;
    }

    return true;
}

bool OBSEPlugin_Load(const OBSEInterface* obse)
{
    g_obseInterface = *obse;

    obse->SetOpcodeBase(0x4300);

    OBSEMessagingInterface* msgIntf = (OBSEMessagingInterface*)obse->QueryInterface(OBSE_MESSAGING_INTERFACE_ID);
    if (msgIntf)
    {
        msgIntf->RegisterListener((void*)&g_pluginInfo, "OBSE", MessageHandler);
    }

    if (!RegisterCommands(const_cast<OBSEInterface*>(obse)))
    {
        return false;
    }

    return true;
}
