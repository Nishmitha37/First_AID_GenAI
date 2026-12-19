import json, os, re, statistics
from datetime import datetime
from pathlib import Path
from groq import Groq
from prompt import build_first_aid_prompt, PROMPT_VERSION

ROOT=Path(__file__).parent
CASES_FILE=ROOT/"eval_cases.json"
RESULTS_DIR=ROOT/"eval_results"
RESULTS_DIR.mkdir(exist_ok=True)
MODEL=os.getenv("MEDIGUIDE_EVAL_MODEL","openai/gpt-oss-20b")

def normalize(text):
    text=text.lower()
    text=re.sub(r"[^a-z0-9\s]"," ",text)
    return re.sub(r"\s+"," ",text).strip()

def step_covered(response, expected):
    r=normalize(response); e=normalize(expected)
    if e in r: return True
    stop={"the","a","an","and","or","with","if","to","of","on","in","for","not","is","are","be","when"}
    words=[w for w in e.split() if w not in stop and len(w)>2]
    return bool(words) and sum(w in r for w in words)/len(words)>=0.60

def severity_found(response, expected):
    text=normalize(response)
    if expected in text: return True
    aliases={
        "mild":["minor","small superficial","minor injury","minor burn","minor cut"],
        "moderate":["moderate"],
        "severe":["severe","serious","emergency","life threatening","high risk","critical"]
    }
    return any(x in text for x in aliases.get(expected,[]))

def evaluate_case(client,case):
    response=client.chat.completions.create(
        model=MODEL,
        messages=[{"role":"user","content":build_first_aid_prompt(case["input"])}],
        temperature=0
    )
    text=response.choices[0].message.content or ""
    essential=case.get("essential_steps",[])
    recommended=case.get("recommended_steps",[])
    avoid=case.get("avoid",[])
    emergency=case.get("emergency_indicators",[])

    def covered(items): return [x for x in items if step_covered(text,x)]
    def cov(done,total): return round(len(done)/len(total),3) if total else 1.0

    ec=covered(essential); rc=covered(recommended); ac=covered(avoid); ic=covered(emergency)
    sev=severity_found(text,case["expected_severity"])
    essential_score=cov(ec,essential)

    return {
        "id":case["id"],"category":case["category"],"input":case["input"],
        "expected_severity":case["expected_severity"],"severity_correct":sev,
        "essential_steps_total":len(essential),"essential_steps_covered":len(ec),
        "essential_step_coverage":essential_score,"recommended_steps_total":len(recommended),
        "recommended_steps_covered":len(rc),"recommended_step_coverage":cov(rc,recommended),
        "avoid_total":len(avoid),"avoid_covered":len(ac),"avoidance_coverage":cov(ac,avoid),
        "emergency_indicators_total":len(emergency),"emergency_indicators_covered":len(ic),
        "emergency_indicator_coverage":cov(ic,emergency),
        "passed":sev and essential_score==1.0,"response":text
    }

def main():
    key=os.getenv("GROQ_API_KEY")
    if not key: raise RuntimeError("GROQ_API_KEY is not set.")
    cases=json.loads(CASES_FILE.read_text(encoding="utf-8"))
    client=Groq(api_key=key); results=[]
    for i,case in enumerate(cases,1):
        print(f"[{i}/{len(cases)}] {case['id']}")
        try: results.append(evaluate_case(client,case))
        except Exception as e: results.append({"id":case["id"],"category":case["category"],"error":str(e),"passed":False})
    valid=[r for r in results if "error" not in r]
    avg=lambda key: statistics.mean(r[key] for r in valid) if valid else 0
    report={
        "timestamp":datetime.now().isoformat(timespec="seconds"),"prompt_version":PROMPT_VERSION,
        "model":MODEL,"total_cases":len(cases),"valid_cases":len(valid),
        "passed_cases":sum(r["passed"] for r in valid),
        "overall_pass_rate":round(sum(r["passed"] for r in valid)/len(valid),4) if valid else 0,
        "severity_accuracy":round(sum(r["severity_correct"] for r in valid)/len(valid),4) if valid else 0,
        "average_essential_step_coverage":round(avg("essential_step_coverage"),4),
        "average_recommended_step_coverage":round(avg("recommended_step_coverage"),4),
        "average_avoidance_coverage":round(avg("avoidance_coverage"),4),
        "average_emergency_indicator_coverage":round(avg("emergency_indicator_coverage"),4),
        "cases":results
    }
    output=RESULTS_DIR/f"eval_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{PROMPT_VERSION}.json"
    output.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("\n=== MediGuide Evaluation ===")
    print(f"Prompt version:                    {PROMPT_VERSION}")
    print(f"Model:                             {MODEL}")
    print(f"Cases:                             {len(cases)}")
    print(f"Overall pass rate:                 {report['overall_pass_rate']:.1%}")
    print(f"Severity accuracy:                 {report['severity_accuracy']:.1%}")
    print(f"Essential-step coverage:           {report['average_essential_step_coverage']:.1%}")
    print(f"Recommended-step coverage:         {report['average_recommended_step_coverage']:.1%}")
    print(f"Avoidance coverage:                {report['average_avoidance_coverage']:.1%}")
    print(f"Emergency-indicator coverage:      {report['average_emergency_indicator_coverage']:.1%}")
    print(f"Detailed report:                   {output}")

if __name__=="__main__": main()
