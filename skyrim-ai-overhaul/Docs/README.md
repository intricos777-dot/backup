<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Realistic AI Overhaul for Skyrim

An advanced AI overhaul mod for Skyrim SE that enhances NPC behavior, combat, detection, dialogue systems, and scheduling.

## Features

### AI Core
- RealisticAI_AIManager - Central AI manager for tracking and processing
- RealisticAI_AIConfig - Configuration system for AI behavior

### Combat System
- RealisticAI_CombatStyleManager - AI combat tactics and coordination
- RealisticAI_CombatTactics - Dynamic combat behaviors
- RealisticAI_GroupCoordination - Squad tactics and support
- RealisticAI_ThreatAssessment - Target evaluation and prioritization

### Detection & Investigation
- RealisticAI_DetectionManager - Sensory systems and awareness
- RealisticAI_SensorySystem - Perception and awareness mechanisms
- RealisticAI_MemorySystem - Environmental memory and recall
- RealisticAI_InvestigationBehavior - Investigative actions

### Dialogue & Relationships
- RealisticAI_DialogueManager - AI dialogue system
- RealisticAI_TopicSystem - Conversation topics and branching
- RealisticAI_RelationshipDialogue - Relationship-based dialogue
- RealisticAI_RelationshipManager - Relationship tracking and dynamics
- RealisticAI_ReputationSystem - Reputation management
- RealisticAI_FactionDynamics - Faction interaction and loyalty

### Scheduling & Daily Routines
- RealisticAI_ScheduleManager - Activity scheduling
- RealisticAI_NeedsSystem - Need-based behavior
- RealisticAI_DynamicRoutines - Adaptive routines
- RealisticAI_SocialBehavior - Social interactions

### Systems & Utilities
- RealisticAI_AlchemyOverhaul - Enhanced alchemy
- RealisticAI_EnchantingOverhaul - Advanced enchanting
- RealisticAI_EnvironmentalSynergist - Environmental interactions
- RealisticAI_AlchemyInterface - Alchemy system integration
- RealisticAI_ArrayUtils - Utility functions
- RealisticAI_DebugLogger - Logging and debugging
- RealisticAI_EventManager - Event system
- RealisticAI_MathUtils - Math utilities
- RealisticAI_MCMMenu - MCM integration

## Installation

1. Place all .pex files from the Build/Scripts directory into your Skyrim Data folder
2. Add RealisticAIOverhaul.esp plugin (requires creation)
3. Configure mod settings in Data/RealisticAI_Config.ini

## Configuration

Use the in-game MCM menu (if installed) or edit Data/RealisticAI_Config.ini to adjust:
- Detection sensitivity
- Combat difficulty
- Schedule adherence
- Dialogue frequency
- Relationship decay rates
- Debug modes

## Usage

The mod automatically manages all NPCs in the managed actor list. Toggle with:
- Enable/disable overall AI
- Debug mode for logging

## Key Features

- **Frame-based processing**: Actors processed in batches to maintain performance
- **Structured AI components**: Modular system for easy modification
- **Realistic behaviors**: AI adapts to situations, relationships, and environment
- **Configurable**: Extensive settings for customization
- **Event-driven**: Responds to combat, detection, dialogue, and relationship changes

## Build Process

Source scripts are located in Source/Scripts/ and can be transposed using Tools/transpile.js
Compiled to Build/Scripts/Source/ and then compiled to .pex files using the Papyrus compiler.

## Dependencies

- Skyrim Special Edition with SKSE
- Papyrus compiler (https://github.com/falloutmodding/papyrus-compiler)
- Optional: MCM framework for settings menu

## Technical Details

All scripts have been upgraded from Object-based to Form-based inheritance for Papyrus compiler compatibility. The system uses:
- Array types converted to [] syntax
- Function aliases for script references
- Struct-based data storage
- Global instances for manager singletons
