// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
#include "campaign.h"
#include "mission.h"
#include <cstdio>

namespace tehi {

static const char* CAMPAIGN_MISSION_IDS[] = {
    "/home/livings/Projects/ringworld-redux/maps/primer.json",
    "/home/livings/Projects/ringworld-redux/maps/signal_lost.json",
    "/home/livings/Projects/ringworld-redux/maps/breach_zero.json",
    "/home/livings/Projects/ringworld-redux/maps/spire_echo.json",
    "/home/livings/Projects/ringworld-redux/maps/deep_field.json",
    "/home/livings/Projects/ringworld-redux/maps/arc_collapse.json",
    "/home/livings/Projects/ringworld-redux/maps/blood_glitch.json",
    "/home/livings/Projects/ringworld-redux/maps/boarding_action.json",
    "/home/livings/Projects/ringworld-redux/maps/canyon_firefight.json",
    "/home/livings/Projects/ringworld-redux/maps/carousel.json",
    "/home/livings/Projects/ringworld-redux/maps/chill_out.json",
    "/home/livings/Projects/ringworld-redux/maps/creek_assault.json",
    "/home/livings/Projects/ringworld-redux/maps/damnation.json",
    "/home/livings/Projects/ringworld-redux/maps/derelict.json",
    "/home/livings/Projects/ringworld-redux/maps/final_countdown.json",
    "/home/livings/Projects/ringworld-redux/maps/hang_em_high.json",
    "/home/livings/Projects/ringworld-redux/maps/longest.json",
    "/home/livings/Projects/ringworld-redux/maps/outpost.json",
    "/home/livings/Projects/ringworld-redux/maps/prisoner.json",
    "/home/livings/Projects/ringworld-redux/maps/putput.json",
    "/home/livings/Projects/ringworld-redux/maps/ratrace.json",
    "/home/livings/Projects/ringworld-redux/maps/sidewinder.json",
    "/home/livings/Projects/ringworld-redux/maps/timberland.json",
    "/home/livings/Projects/ringworld-redux/maps/warehouse.json"
};

bool Campaign::initialize() {
    m_missions.clear();
    m_index = 0;
    for (const char* path : CAMPAIGN_MISSION_IDS) {
        tehi::Mission m;
        if (!m.initialize(path)) continue;
        CampaignMission cm;
        cm.id = m.id();
        cm.name = m.name();
        cm.description = m.description();
        cm.map = path;
        m_missions.push_back(cm);
    }
    std::printf("[Campaign] Loaded %u missions\n", (unsigned)m_missions.size());
    for (size_t i = 0; i < m_missions.size(); ++i) {
        std::printf("[Campaign] %u. %s — %s\n", (unsigned)i + 1, m_missions[i].id.c_str(), m_missions[i].name.c_str());
    }
    return !m_missions.empty();
}

} // namespace tehi
