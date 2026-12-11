# Created and owned by Shoukhin.
"""Replay health observations with deterministic transition thresholds."""
import argparse
import json
import math

def _time(value,field):
    if type(value) not in (int,float):
        raise ValueError(field+" must be numeric")
    try:
        n=float(value)
    except OverflowError:
        raise ValueError("invalid "+field) from None
    if not math.isfinite(n) or n<0:
        raise ValueError("invalid "+field)
    return n

def replay(samples,failure_threshold=3,recovery_threshold=2,max_gap_seconds=30):
    for n in (failure_threshold,recovery_threshold):
        if type(n) is not int or n<1:
            raise ValueError("threshold must be a positive integer")
    gap=_time(max_gap_seconds,"max_gap_seconds")
    if gap<=0 or not isinstance(samples,list):
        raise ValueError("positive gap and sample list required")
    state="unknown"
    successes=failures=0
    previous=None
    events=[]
    for sample in samples:
        if not isinstance(sample,dict) or type(sample.get("ok")) is not bool:
            raise ValueError("invalid sample")
        now=_time(sample.get("at"),"timestamp")
        if previous is not None and now<=previous:
            raise ValueError("timestamps must strictly increase")
        if previous is not None and now-previous>gap:
            if state!="unknown":
                events.append({"at":now,"from":state,"to":"unknown","reason":"sample_gap"})
            state="unknown"
            successes=failures=0
        if sample["ok"]:
            successes=min(recovery_threshold,successes+1)
            failures=0
            target="healthy" if successes>=recovery_threshold else state
        else:
            failures=min(failure_threshold,failures+1)
            successes=0
            target="unhealthy" if failures>=failure_threshold else state
        if target!=state:
            events.append({"at":now,"from":state,"to":target,"reason":"threshold"})
            state=target
        previous=now
    return {"state":state,"samples":len(samples),"last_observed_at":previous,
            "success_streak":successes,"failure_streak":failures,"transitions":events}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("file")
    a=p.parse_args()
    try:
        with open(a.file,encoding="utf-8") as f:
            x=json.load(f)
        if not isinstance(x,dict):
            raise ValueError("object required")
        print(json.dumps(replay(x.get("samples"),x.get("failure_threshold",3),
                                x.get("recovery_threshold",2),x.get("max_gap_seconds",30)),indent=2))
    except (OSError,ValueError):
        p.error("invalid health sample inventory")
if __name__=="__main__":
    main()
