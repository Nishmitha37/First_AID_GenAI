import json, os
from datetime import datetime
from pathlib import Path
from groq import Groq
from severity_classifier import classify_severity

ROOT=Path(__file__).parent
CASES_FILE=ROOT.parent/"eval_cases.json"
OUT=ROOT/"eval_results"; OUT.mkdir(exist_ok=True)
MODEL=os.getenv("MEDIGUIDE_EVAL_MODEL","openai/gpt-oss-20b")

def prompt(s):
    return f"""You are a first-aid guidance assistant. Give safe, clear, evidence-based first-aid guidance.
Situation: {s}
Use:
Situation Assessment:
Immediate Steps:
1.
2.
3.
What to Avoid:
-
When to Seek Emergency Care:
-"""

def main():
    key=os.getenv("GROQ_API_KEY")
    if not key: raise RuntimeError("GROQ_API_KEY is not set.")
    if not CASES_FILE.exists(): raise FileNotFoundError(f"Could not find {CASES_FILE}")
    cases=json.loads(CASES_FILE.read_text(encoding="utf-8"))
    client=Groq(api_key=key); results=[]
    for i,c in enumerate(cases,1):
        print(f"[{i}/{len(cases)}] {c['id']}")
        cls=classify_severity(c["input"])
        r={"id":c["id"],"category":c.get("category", "unknown"),"input":c["input"],
           "expected_severity":c["expected_severity"],
           "independent_severity":cls["severity"],"severity_score":cls["score"],
           "matched_indicators":cls["matched_indicators"],
           "classifier_correct":cls["severity"]==c["expected_severity"]}
        try:
            ans=client.chat.completions.create(model=MODEL,messages=[{"role":"user","content":prompt(c["input"])}],temperature=0)
            r["llm_response"]=ans.choices[0].message.content or ""
        except Exception as e: r["error"]=str(e)
        results.append(r)
    acc=sum(x["classifier_correct"] for x in results)/len(results) if results else 0
    report={"timestamp":datetime.now().isoformat(timespec="seconds"),"classifier":"deterministic rule-based","model_for_guidance":MODEL,"cases":len(results),"independent_severity_accuracy":round(acc,4),"results":results}
    out=OUT/f"severity_eval_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    out.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("\n=== Independent Severity Evaluation ===")
    print("Classifier:        deterministic rule-based")
    print(f"Cases:             {len(results)}")
    print(f"Accuracy:          {acc:.1%}")
    print(f"Detailed report:   {out}")

if __name__=="__main__": main()
