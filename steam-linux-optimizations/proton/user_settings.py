# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# managed by steam-linux-optimizations/scripts/setup-shader-cache.sh
# Proton user_settings.py — applied to every Windows game run through this
# Proton build. Deployed into each Proton/GE-Proton directory by the installer.
#
# Proton only applies a key if it is not already present in the environment,
# so a live environment.d/clone of this file takes precedence.
import os

_root = os.path.join(os.path.expanduser("~"), ".cache", "shader-cache")
_appid = (
    os.environ.get("SteamAppId")
    or os.environ.get("SteamGameId")
    or os.environ.get("STEAM_COMPAT_APP_ID")
    or "default"
)
_app = os.path.join(_root, "proton", _appid)

for _dir in (_root, _app, os.path.join(_app, "dxvk"), os.path.join(_app, "vkd3d")):
    try:
        os.makedirs(_dir, exist_ok=True)
    except OSError:
        pass

user_settings = {
    # Driver-level GL + Vulkan pipeline caches (content-hashed, shared safely)
    "MESA_SHADER_CACHE_DIR": os.path.join(_root, "mesa"),
    "MESA_SHADER_CACHE_MAX_SIZE": "8G",
    "__GL_SHADER_DISK_CACHE": "1",
    "__GL_SHADER_DISK_CACHE_PATH": os.path.join(_root, "nvidia"),
    "__GL_SHADER_DISK_CACHE_SIZE": "8589934592",
    "__GL_SHADER_DISK_CACHE_SKIP_CLEANUP": "1",
    # Translation-layer caches: per-app directory to avoid cross-game collisions
    "DXVK_STATE_CACHE": "1",
    "DXVK_STATE_CACHE_PATH": os.path.join(_app, "dxvk"),
    "VKD3D_SHADER_CACHE_PATH": os.path.join(_app, "vkd3d"),
}
