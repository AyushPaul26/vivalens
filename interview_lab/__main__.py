"""CLI: python -m interview_lab [benchmark|audit TRACE.json]."""
import argparse, json
from pathlib import Path
from .engine import benchmark, score_endpoint, validate_evidence

def audit_file(data):
    transcript=data["transcript"]
    if not isinstance(transcript,str) or not isinstance(data["quotes"],list) or any(not isinstance(q,str) for q in data["quotes"]):
        raise ValueError("Expected transcript string and a list of quote strings")
    return {"kind":"trace_audit","trace_kind":data.get("trace_kind","user_supplied_unverified"),"endpoint":score_endpoint(data["reply_ms"],data["true_end_ms"]),
            "evidence":[{"quote":q,"literal_match":validate_evidence(transcript,q)} for q in data["quotes"]],
            "warning":"Literal quote matching does not establish semantic correctness; completion labels must come from independent reviewers."}

def main():
    p=argparse.ArgumentParser(description="Offline interviewer behavior QA (not candidate scoring)")
    p.add_argument("mode",choices=("benchmark","audit"),nargs="?",default="benchmark")
    p.add_argument("trace",nargs="?")
    p.add_argument("--out",type=Path)
    a=p.parse_args()
    try:
        if a.mode=="audit":
            if not a.trace: p.error("audit requires a trace JSON file")
            result=audit_file(json.loads(Path(a.trace).read_text(encoding="utf-8")))
        else:
            if a.trace: p.error("benchmark takes no trace file")
            result=benchmark()
    except (OSError,ValueError,KeyError,TypeError) as exc:
        p.error(str(exc))
    out=json.dumps(result,indent=2,allow_nan=False)+"\n"
    if a.out: a.out.write_text(out,encoding="utf-8")
    else: print(out,end="")

if __name__=="__main__":
    main()
