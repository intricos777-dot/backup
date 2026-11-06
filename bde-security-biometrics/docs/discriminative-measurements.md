<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Discriminative measurements

What this system can and cannot distinguish, measured rather than asserted.
Run these before relying on BDE for anything.

## Audio spectrum path (`bde-sensor.py`)

Feature: Hann window -> rfft -> 64 bins, 20-8000 Hz. Match: Pearson
correlation >= 0.85.

| comparison | correlation | verdict at 0.85 |
|---|---|---|
| two INDEPENDENT ambient recordings, same room, different sessions | 0.9991-0.9999 | granted |
| same source re-captured (the intended genuine case) | 0.9498 | granted |
| attacker's own broadband noise source (fan, TV hiss, dryer) | 0.9996-0.9999 | granted |
| near-silence, nobody present | -0.1998 | denied |
| flat/white noise | 0.0126 | denied |

The feature is dominated by the 1/f spectral tilt of the room. Any two
recordings from the same acoustic environment clear the threshold, and so does
an attacker's own noise source. **This distinguishes the room, not the person,
and is replayable.**

On this host it is also dead in practice: `arecord -l` lists no capture device,
so `sounddevice` has nothing to record.

## Touchpad path (`bde-touchpad.py`)

Feature: 32-element vector from touch events (count, mean/min/max position,
pressure, duration, plus the first five contacts). Match: same correlation
threshold.

| comparison | correlation | verdict at 0.85 |
|---|---|---|
| same user, slight variation (+3 pressure, +6% duration) | 1.0000 | granted |
| completely different touch pattern | 0.9124-0.9575 | granted |
| z-scored, same user | 1.0000 | granted |
| z-scored, different user | 0.9124 | granted |

Z-scoring does not help. `features_from_swipes` places absolute finger position
(dx ~3200, dy ~2100) in the vector, and those magnitudes dominate the
correlation, so essentially any touchpad input scores above threshold. The
behavioural quantities that might separate people (pressure, timing) are
swamped by the positional ones.

**This does not identify a person either.**

## What would be needed

Correlation over a vector of mixed-magnitude, fixed-position features is the
wrong tool. Separating people by touch requires a classifier over
scale-invariant behavioural features (pressure distribution, contact-duration
histogram, inter-touch interval statistics, swipe curvature), trained per user,
with a measured false-accept rate. That is a different project from this one.

## Consequence for use

Neither path is a biometric. Neither is a second factor. Do not use BDE as the
sole gate on a privileged action, and do not describe it as identifying a
person by heart or brain activity -- it measures neither.

The daemon fixes in commit 71c95b1 (peer-uid authorisation, root-only
enrollment) are worth keeping regardless: they stop any local process from
overwriting the enrolled profile. They make the system behave correctly; they
do not make it identify anyone.
