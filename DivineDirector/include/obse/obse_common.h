// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
#pragma once

#ifndef _OBSE_COMMON_H_
#define _OBSE_COMMON_H_

#include <stdint.h>
#include <stddef.h>

typedef uint8_t UInt8;
typedef uint16_t UInt16;
typedef uint32_t UInt32;
typedef uint64_t UInt64;
typedef int8_t SInt8;
typedef int16_t SInt16;
typedef int32_t SInt32;
typedef int64_t SInt64;

typedef float Float32;
typedef double Float64;

#ifndef NULL
#define NULL nullptr
#endif

#define MAX_PATH 260

#define OBSE_VERSION_INTEGER 20
#define OBSE_VERSION_INTEGER_MINOR 4
#define OBSE_VERSION_INTEGER_BETA 0

#define MAKE_EXE_VERSION(major, minor, beta) ((major << 24) | (minor << 16) | (beta << 8))
#define GET_EXE_VERSION_MAJOR(ver) ((ver >> 24) & 0xFF)
#define GET_EXE_VERSION_MINOR(ver) ((ver >> 16) & 0xFF)
#define GET_EXE_VERSION_BETA(ver) ((ver >> 8) & 0xFF)

#define OBSE_VERSION MAKE_EXE_VERSION(OBSE_VERSION_INTEGER, OBSE_VERSION_INTEGER_MINOR, OBSE_VERSION_INTEGER_BETA)

#endif
