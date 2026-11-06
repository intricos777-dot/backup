/*
 * Boat Travel System for The Elder Scrolls: Elsweyr
 * Connects Elsweyr and Black Marsh via boat fast-travel
 * Scripts for Skyrim SE / Creation Kit
*/

// ─── BoatTravelManager.psc ───────────────────────────────────────
Scriptname BoatTravelManager extends ObjectReference

// Configuration
int property BoatTravelCost = 50 Auto
int property MinLevel = 1 Auto
bool property RequireQuest = false Auto
QuestProperty RequiredQuest Auto

// Travel destinations
struct TravelRoute
    string departureMarker
    string arrivalMarker
    string departureName
    string arrivalName
    float travelTimeHours
    int cost
    bool requiresQuest
    string requiredQuestID
EndStruct

TravelRoute[] property TravelRoutes Auto

// Internal state
ObjectReference[] DepartureMarkers
ObjectReference[] ArrivalMarkers
bool IsTraveling = false
Actor PlayerRef

// ─── Initialization ─────────────────────────────────────────────
Event OnInit()
    PlayerRef = Game.GetPlayer()
    CacheMarkers()
    RegisterForModEvent("BoatTravel_RequestTravel", "OnTravelRequest")
    RegisterForModEvent("BoatTravel_CancelTravel", "OnTravelCancel")
EndEvent

Function CacheMarkers()
    DepartureMarkers = new ObjectReference[TravelRoutes.Length]
    ArrivalMarkers = new ObjectReference[TravelRoutes.Length]
    
    for i = 0; i < TravelRoutes.Length; i++
        DepartureMarkers[i] = Game.GetFormFromFile(TravelRoutes[i].departureMarker, "TheElderScrollsElsweyr.esp") as ObjectReference
        ArrivalMarkers[i] = Game.GetFormFromFile(TravelRoutes[i].arrivalMarker, "TheElderScrollsElsweyr.esp") as ObjectReference
    EndFor
EndFunction

// ─── Public API ─────────────────────────────────────────────────
Function ShowTravelMenu() native
    ; Opens custom boat travel UI
EndFunction

Function CanTravel(int routeIndex) bool
    if routeIndex < 0 || routeIndex >= TravelRoutes.Length
        return false
    EndIf
    
    TravelRoute route = TravelRoutes[routeIndex]
    
    ; Check level requirement
    if PlayerRef.GetLevel() < MinLevel
        return false
    EndIf
    
    ; Check quest requirement
    if route.requiresQuest
        Quest quest = Game.GetFormFromFile(route.requiredQuestID, "TheElderScrollsElsweyr.esp") as Quest
        if quest && quest.GetStage() < 100  ; Not completed
            return false
        EndIf
    EndIf
    
    ; Check gold
    if PlayerRef.GetGold() < route.cost
        return false
    EndIf
    
    return true
EndFunction

Function StartTravel(int routeIndex)
    if !CanTravel(routeIndex)
        Debug.Notification("Cannot travel this route.")
        return
    EndIf
    
    TravelRoute route = TravelRoutes[routeIndex]
    IsTraveling = true
    
    ; Deduct gold
    PlayerRef.RemoveItem(Game.GetForm(0x0000000F), route.cost)  ; Gold
    
    ; Fade out
    Game.FadeOut(1.0)
    
    ; Wait for fade
    Utility.Wait(1.0)
    
    ; Teleport
    ObjectReference arrivalMarker = ArrivalMarkers[routeIndex]
    if arrivalMarker
        PlayerRef.MoveTo(arrivalMarker)
    EndIf
    
    ; Advance game time
    Game.AdvanceTime(route.travelTimeHours)
    
    ; Fade in
    Game.FadeIn(1.0)
    IsTraveling = false
    
    ; Notify
    Debug.Notification("Arrived at " + route.arrivalName)
EndFunction

// ─── Event Handlers ─────────────────────────────────────────────
Event OnTravelRequest(string routeName)
    for i = 0; i < TravelRoutes.Length; i++
        if TravelRoutes[i].departureName == routeName
            StartTravel(i)
            break
        EndIf
    EndFor
EndEvent

Event OnTravelCancel()
    IsTraveling = false
EndEvent

// ─── Save/Load ──────────────────────────────────────────────────
Event OnSave()
    ; Save state
EndEvent

Event OnLoad()
    CacheMarkers()
EndEvent

// ─── Utility ────────────────────────────────────────────────────
Function GetAvailableRoutes() string[]
    string[] available = new string[0]
    for i = 0; i < TravelRoutes.Length; i++
        if CanTravel(i)
            available.push_back(TravelRoutes[i].departureName + " -> " + TravelRoutes[i].arrivalName)
        EndIf
    EndFor
    return available
EndFunction


// ═══════════════════════════════════════════════════════════════════
// ─── BoatTravelUI.swf / BoatTravelMenu.xml (Scaleform UI) ───────
// ═══════════════════════════════════════════════════════════════════

/*
<?xml version="1.0" encoding="utf-8"?>
<BoatTravelMenu>
    <Background>
        <Image source="Textures/UI/BoatTravel/bg.dds" />
    </Background>
    
    <Title>
        <Text font="Fonts/Bloodborne.ttf" size="32" color="#D4A574">BOAT TRAVEL</Text>
    </Title>
    
    <RouteList id="RouteList">
        <ItemTemplate>
            <Button>
                <Background normal="Textures/UI/BoatTravel/btn_normal.dds" 
                           hover="Textures/UI/BoatTravel/btn_hover.dds"
                           disabled="Textures/UI/BoatTravel/btn_disabled.dds" />
                <RouteName font="Fonts/Regular.ttf" size="18" color="#FFFFFF" />
                <Cost font="Fonts/Regular.ttf" size="16" color="#D4A574" />
                <Time font="Fonts/Regular.ttf" size="14" color="#AAAAAA" />
            </Button>
        </ItemTemplate>
    </RouteList>
    
    <PlayerGold>
        <Icon source="Textures/UI/Icons/gold.dds" />
        <Amount font="Fonts/Regular.ttf" size="20" color="#FFD700" />
    </PlayerGold>
    
    <Buttons>
        <TravelButton text="BOARD" enabled="false" />
        <CancelButton text="STAY" />
    </Buttons>
    
    <MapPreview>
        <Image id="RouteMap" />
    </MapPreview>
</BoatTravelMenu>
*/


// ═══════════════════════════════════════════════════════════════════
// ─── BoatTravelUI.as (ActionScript 3 for Scaleform) ──────────────
// ═══════════════════════════════════════════════════════════════════

/*
package com.bethesda.elsweyr.ui
{
    import flash.display.MovieClip;
    import flash.events.MouseEvent;
    import flash.events.Event;
    import scaleform.gfx.ExternalInterface;
    
    public class BoatTravelUI extends MovieClip
    {
        private var routes:Array;
        private var selectedIndex:int = -1;
        private var playerGold:int = 0;
        
        public function BoatTravelUI()
        {
            super();
            addEventListener(Event.ADDED_TO_STAGE, onAdded);
        }
        
        private function onAdded(e:Event):void
        {
            RouteList.dataProvider = new DataProvider();
            TravelButton.enabled = false;
            
            TravelButton.addEventListener(MouseEvent.CLICK, onTravelClick);
            CancelButton.addEventListener(MouseEvent.CLICK, onCancelClick);
            RouteList.addEventListener(Event.CHANGE, onRouteSelect);
            
            // Request routes from Papyrus
            ExternalInterface.call("GetAvailableRoutes");
        }
        
        public function SetRoutes(routeData:Array):void
        {
            routes = routeData;
            RouteList.dataProvider = new DataProvider(routes);
        }
        
        public function SetPlayerGold(gold:int):void
        {
            playerGold = gold;
            PlayerGold.Amount.text = gold.toString();
        }
        
        private function onRouteSelect(e:Event):void
        {
            selectedIndex = RouteList.selectedIndex;
            TravelButton.enabled = (selectedIndex >= 0);
            
            if (selectedIndex >= 0 && selectedIndex < routes.length)
            {
                var route:Object = routes[selectedIndex];
                // Update map preview
                RouteMap.source = "Textures/UI/BoatTravel/maps/" + route.mapImage;
            }
        }
        
        private function onTravelClick(e:MouseEvent):void
        {
            if (selectedIndex >= 0)
            {
                ExternalInterface.call("StartTravel", selectedIndex);
                CloseMenu();
            }
        }
        
        private function onCancelClick(e:MouseEvent):void
        {
            CloseMenu();
        }
        
        private function CloseMenu():void
        {
            ExternalInterface.call("CloseBoatTravelMenu");
            this.visible = false;
        }
    }
}
*/


// ═══════════════════════════════════════════════════════════════════
// ─── BoatMarker.psc (Reference script for boat markers) ──────────
// ═══════════════════════════════════════════════════════════════════

Scriptname BoatMarker extends ObjectReference

// Marker properties
int property MarkerType = 0 Auto  ; 0=Departure, 1=Arrival
string property LocationName = "" Auto
string property ConnectedRegion = "" Auto  ; "Elsweyr" or "BlackMarsh"
float property TravelTimeHours = 6.0 Auto
int property TravelCost = 50 Auto

// Visual
ObjectReference property BoatModel Auto
ParticleSystem property DockParticles Auto

Event OnInit()
    if DockParticles
        DockParticles.Play()
    EndIf
EndEvent

Event OnPlayerActivate(ObjectReference akActionRef)
    if akActionRef == Game.GetPlayer()
        ShowTravelMenu()
    EndIf
EndEvent

Function ShowTravelMenu()
    BoatTravelManager mgr = GetBoatTravelManager()
    if mgr
        mgr.ShowTravelMenu()
    EndIf
EndFunction

Function GetBoatTravelManager() global
    ; Find the manager in the world
    Form mgrForm = Game.GetFormFromFile(0x800, "TheElderScrollsElsweyr.esp")
    return mgrForm as BoatTravelManager
EndFunction


// ═══════════════════════════════════════════════════════════════════
// ─── TravelRoutes.json (Data-driven routes) ──────────────────────
// ═══════════════════════════════════════════════════════════════════

/*
{
    "routes": [
        {
            "id": "senchal_to_lilmoth",
            "departureMarker": "BoatMarker_Senchal_Departure",
            "arrivalMarker": "BoatMarker_Lilmoth_Arrival",
            "departureName": "Senchal (Elsweyr)",
            "arrivalName": "Lilmoth (Black Marsh)",
            "travelTimeHours": 8.0,
            "cost": 75,
            "requiresQuest": false,
            "requiredQuestID": "",
            "mapImage": "senchal_lilmoth.dds",
            "description": "Cross the Topal Bay to the City of Lilmoth. Watch for Sload slavers."
        },
        {
            "id": "riverhold_to_gideon",
            "departureMarker": "BoatMarker_Riverhold_Departure",
            "arrivalMarker": "BoatMarker_Gideon_Arrival",
            "departureName": "Riverhold (Elsweyr)",
            "arrivalName": "Gideon (Black Marsh)",
            "travelTimeHours": 12.0,
            "cost": 100,
            "requiresQuest": true,
            "requiredQuestID": "Quest_OpenBorderTrade",
            "mapImage": "riverhold_gideon.dds",
            "description": "River journey up the Niiben. Requires trade agreement with Black Marsh."
        },
        {
            "id": "dune_to_blackrose",
            "departureMarker": "BoatMarker_Dune_Departure",
            "arrivalMarker": "BoatMarker_Blackrose_Arrival",
            "departureName": "Dune (Elsweyr)",
            "arrivalName": "Blackrose (Black Marsh)",
            "travelTimeHours": 10.0,
            "cost": 90,
            "requiresQuest": false,
            "requiredQuestID": "",
            "mapImage": "dune_blackrose.dds",
            "description": "Coastal route past the ruins of Senchal. Argonian smugglers frequent these waters."
        },
        {
            "id": "corinthe_to_stormhold",
            "departureMarker": "BoatMarker_Corinthe_Departure",
            "arrivalMarker": "BoatMarker_Stormhold_Arrival",
            "departureName": "Corinthe (Elsweyr)",
            "arrivalName": "Stormhold (Black Marsh)",
            "travelTimeHours": 14.0,
            "cost": 120,
            "requiresQuest": true,
            "requiredQuestID": "Quest_ShadowscalesAlliance",
            "mapImage": "corinthe_stormhold.dds",
            "description": "Dangerous passage through pirate waters. Shadowscale escort required."
        }
    ],
    
    "markerDefinitions": [
        {
            "editorID": "BoatMarker_Senchal_Departure",
            "position": [ -125000, 85000, 500 ],
            "rotation": [ 0, 0, 45 ],
            "locationName": "Senchal Docks",
            "region": "Elsweyr"
        },
        {
            "editorID": "BoatMarker_Lilmoth_Arrival",
            "position": [ -95000, 115000, 400 ],
            "rotation": [ 0, 0, 225 ],
            "locationName": "Lilmoth Harbor",
            "region": "BlackMarsh"
        },
        {
            "editorID": "BoatMarker_Riverhold_Departure",
            "position": [ -110000, 65000, 600 ],
            "rotation": [ 0, 0, 90 ],
            "locationName": "Riverhold River Gate",
            "region": "Elsweyr"
        },
        {
            "editorID": "BoatMarker_Gideon_Arrival",
            "position": [ -85000, 95000, 550 ],
            "rotation": [ 0, 0, 270 ],
            "locationName": "Gideon Docks",
            "region": "BlackMarsh"
        },
        {
            "editorID": "BoatMarker_Dune_Departure",
            "position": [ -130000, 45000, 800 ],
            "rotation": [ 0, 0, 135 ],
            "locationName": "Dune Coastal Dock",
            "region": "Elsweyr"
        },
        {
            "editorID": "BoatMarker_Blackrose_Arrival",
            "position": [ -105000, 75000, 450 ],
            "rotation": [ 0, 0, 315 ],
            "locationName": "Blackrose Port",
            "region": "BlackMarsh"
        },
        {
            "editorID": "BoatMarker_Corinthe_Departure",
            "position": [ -115000, 75000, 500 ],
            "rotation": [ 0, 0, 30 ],
            "locationName": "Corinthe Bay",
            "region": "Elsweyr"
        },
        {
            "editorID": "BoatMarker_Stormhold_Arrival",
            "position": [ -90000, 105000, 600 ],
            "rotation": [ 0, 0, 210 ],
            "locationName": "Stormhold Wharf",
            "region": "BlackMarsh"
        }
    ]
}
*/


// ═══════════════════════════════════════════════════════════════════
// ─── BoatTravelQuest.psc (Quest for unlocking routes) ────────────
// ═══════════════════════════════════════════════════════════════════

Scriptname BoatTravelQuest extends Quest

// Quest stages
int property Stage_Start = 10 Auto
int property Stage_TalkToCaptain = 20 Auto
int property Stage_CompleteTask = 50 Auto
int property Stage_RouteUnlocked = 100 Auto

QuestProperty RelatedQuest Auto

Event OnInit()
    RegisterForModEvent("BoatTravel_CompleteTask", "OnTaskComplete")
EndEvent

Event OnTaskComplete(string taskID)
    if GetStage() == Stage_CompleteTask
        SetStage(Stage_RouteUnlocked)
        Debug.Notification("New boat route unlocked!")
    EndIf
EndEvent

Function UnlockRoute(string routeID)
    if GetStage() < Stage_RouteUnlocked
        SetStage(Stage_RouteUnlocked)
    EndIf
EndFunction


// ═══════════════════════════════════════════════════════════════════
// ─── CK Setup Instructions ───────────────────────────────────────
// ═══════════════════════════════════════════════════════════════════

/*
CREATION KIT SETUP FOR BOAT TRAVEL SYSTEM:

1. CREATE WORLDSPACE MARKERS:
   - Open both Elsweyr and BlackMarsh worldspaces
   - Place BoatMarker (ObjectReference) at each dock location
   - Attach BoatMarker.psc script
   - Set MarkerType (0=Departure, 1=Arrival)
   - Set LocationName, ConnectedRegion, TravelTimeHours, TravelCost

2. CREATE BOAT TRAVEL MANAGER:
   - Place a single BoatTravelManager in a persistent cell (e.g., ElsweyrDummyCell)
   - Attach BoatTravelManager.psc
   - Fill TravelRoutes array from TravelRoutes.json data
   - Each route needs departure/arrival marker references

3. CREATE QUESTS FOR LOCKED ROUTES:
   - Create BoatTravelQuest for each locked route
   - Set RequiredQuestID in TravelRoutes
   - Design quest to unlock route (e.g., help Argonian captain)

4. UI SETUP:
   - Compile BoatTravelUI.swf from BoatTravelMenu.xml + BoatTravelUI.as
   - Place in Interface/BoatTravel/
   - Register in Interface/boattravelmenu.gfx

5. NAVMESH FOR BOAT PATHS:
   - Generate navmesh in water cells between provinces
   - Or use fast-travel only (no actual boat AI needed)

6. TESTING:
   - coc ElsweyrDummyCell
   - Talk to boat marker
   - Verify travel menu opens
   - Test each route
*/