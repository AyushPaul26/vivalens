"""Offline turn-taking simulation and evidence audit.

No ML inference is performed here. The policies consume only observed events.
"""
from dataclasses import dataclass
import math
import statistics
import re
from typing import Optional

@dataclass(frozen=True)
class Event:
    start_ms: int
    end_ms: int
    text: str

def _validate(events):
    end=0
    for e in events:
        if type(e.start_ms) is not int or type(e.end_ms) is not int or e.start_ms<end or e.end_ms<=e.start_ms or not isinstance(e.text,str):
            raise ValueError("Events must be ordered non-overlapping positive-duration millisecond spans.")
        end=e.end_ms

def _wait_ms(event, policy):
    if policy=="fixed":
        return 450
    text=event.text.strip().lower()
    # Punctuation is an optional upstream transcript cue, not proof of completion.
    if text.endswith((".", "!", "?")):
        return 350
    if re.search(r"\b(?:um|uh|because|and|but|think|so|then|the|a|to|is)$",text):
        return 1000
    return 750

def await_reply(events, policy):
    """Return simulated first-response timestamp; never inspect future text."""
    if policy not in ("fixed","adaptive"):
        raise ValueError("Unknown policy")
    _validate(events)
    pending=None
    for event in events:
        if pending is not None and pending<event.start_ms:
            return pending
        pending=event.end_ms+_wait_ms(event,policy)
    return pending

def score_endpoint(reply_ms, true_end_ms, deadline_ms=800):
    """Evaluate model behavior relative to independently labelled completion."""
    if type(true_end_ms) is not int or true_end_ms<0 or type(deadline_ms) is not int or deadline_ms<0:
        raise ValueError("Invalid completion/deadline")
    if reply_ms is not None and (type(reply_ms) is not int or reply_ms<0):
        raise ValueError("Invalid response time")
    premature=reply_ms is not None and reply_ms<true_end_ms
    delay=None if reply_ms is None or premature else reply_ms-true_end_ms
    return {"premature":premature,"latency_ms":delay,"missed_deadline":reply_ms is None or (delay is not None and delay>deadline_ms)}

def _normalize(text):
    return " ".join(re.findall(r"\w+",text.casefold()))

def validate_evidence(transcript, quote):
    """Literal normalized span check, not a semantic entailment decision."""
    q=_normalize(quote)
    return bool(q and (" "+q+" ") in (" "+_normalize(transcript)+" "))

def cases():
    """Synthetic, transparent stress matrix. No claims of human validation."""
    out=[]
    starts=(100,240,380,520)
    gaps=(100,300,450,600,750,900,1000,1200)
    endings=("The answer is five.","I would use a hash map.","My final answer is O(n).")
    cues=("I think","because","I would check","the next step.")
    for k,first in enumerate(starts):
        for i,gap in enumerate(gaps):
            for j,cue in enumerate(cues):
                for m,ending in enumerate(endings):
                    end=first+gap+220
                    out.append({"id":f"pause-{k}-{i}-{j}-{m}","events":[Event(0,first,cue),Event(first+gap,end,ending)],"true_end_ms":end,"group":"midturn_pause"})
    for k,first in enumerate(starts):
        for m,ending in enumerate(endings+("I am not sure","I think")):
            out.append({"id":f"end-{k}-{m}","events":[Event(0,first,ending)],"true_end_ms":first,"group":"completed_turn"})
    return out

def benchmark():
    data=cases()
    report={"kind":"synthetic_simulation","description":"Generated timings and text cues; no real audio, LLM or human accuracy claim.","cases":len(data),"deadline_ms":800,"policies":{"fixed":"450 ms silence","adaptive":"350–1000 ms based on observed transcript tail"}}
    for policy in ("fixed","adaptive"):
        rows=[score_endpoint(await_reply(c["events"],policy),c["true_end_ms"]) for c in data]
        delay=sorted(r["latency_ms"] for r in rows if r["latency_ms"] is not None)
        report[policy]={"n":len(rows),"premature":sum(r["premature"] for r in rows),"missed_deadline":sum(r["missed_deadline"] for r in rows),"median_latency_ms":statistics.median(delay) if delay else None,"p95_latency_ms":delay[math.ceil(.95*len(delay))-1] if delay else None,"completed_without_interrupt":len(delay)}
    return report
