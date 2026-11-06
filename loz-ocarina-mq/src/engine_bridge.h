// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
#pragma once
#include <cstdint>
#include "../../twilight-elysium/src/engine/engine.h"

namespace loz_oot_mq {
  class EngineBridge {
  public:
    bool init(const char* title, int width, int height);
    int run();
    void shutdown();
  };
}
