# Optical A/B/Z host reference

Run in this directory using Python 3.10+ with only the standard library.

    py -B optical.py
    py -B -m unittest -v

The first command prints a fixed JSON-lines demonstration. The second runs the simulation suite. One Encoder per axis, called serially. No GPIO, serial link, actuator functions or deployment step.

## Input contract

* Send every transition through capture(ms, ab, z), including between polls. AB is 2*A+B. Forward is 00, 01, 11, 10, 00. Set swap=True for the opposite sequence. Choose index_ab in the actual input encoding. Forty-eight cycles at four edges each give 192 counts per disc turn, 1.875 degrees per count. This is single-turn resolution only. It establishes neither mechanical accuracy nor a joint or multi-turn datum.
* Z is a **conditioned** once-per-turn marker occupying exactly one AB state, default 00. Its transitions coincide atomically with entry and exit in either direction. Raw asynchronous pulses need separate conditioning. No pulse width, edge ordering, polarity, optical alignment or physical phase has been verified. Re-entry after reversing across zero is legitimate. A stationary high is accepted, while a second pulse away from zero or a missing marker at zero invalidates the estimate.
* At startup and after any fault, observe low then enter the marker with qualified=True on that specific transition. This input represents an independent, externally validated reference event. Never tie it high or derive it from Z alone. The demo and tests simulate it. A premature or persistent high, ordinary valid edges and polling cannot restore position. A fault discards history. Log fault snapshots when returned because later samples can report unreferenced.
* Use nondecreasing, unwrapped integer milliseconds. Provide fresh acquisition heartbeats even while stationary, strictly less than 50 ms apart by default. read(ms) expires the estimate without renewing it. The first sample after a timeout reports stale and seeds new history. Time moving backwards invalidates position. Reset after a clock epoch change. Pass intact=False on any known capture loss or hardware fault. Legal-looking skipped edges, stuck signals with false heartbeats and an incorrect first qualified marker cannot always be diagnosed in software.
* acquisition advances modulo 2^32 on well-formed, intact samples including those revealing a transition fault. It resets to zero on reset. Consumers must inspect health on each update and expire cached snapshots independently. Only referenced has a numeric count. No receiver, sequence replay protection or on-wire encoding is supplied.

## Review boundary

Read-only references were the local 6dof-arm-offline STATUS.md and the public LucasDo2/Robotic-ARM files under firmware/angle-telemetry-prototype, specifically host_protocol/telemetry.hpp and attiny1604/core.inc. Their v1 magnetic flags and sampled AS5600 path stay untouched. The proposed optical-abz v2 label applies only to these host snapshots. It reserves no public protocol ID. Capture timing, real index conditioning, independent reference qualification and any future transport require separate review. This AI-assisted simulation provides no hardware or safety qualification.
