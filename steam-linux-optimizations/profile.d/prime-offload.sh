# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# NVIDIA PRIME Offload
export __NV_PRIME_RENDER_OFFLOAD=1
export __GLX_VENDOR_LIBRARY_NAME=nvidia
export __VK_LAYER_NV_optimus=NVIDIA_only

# Intel iGPU (Alder Lake-P / Gen12) GL driver. Modern Mesa auto-selects
# iris for Gen8+; i965 does not support Gen12 and must not be forced.
export MESA_LOADER_DRIVER_OVERRIDE=iris
