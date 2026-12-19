import json, re
from pathlib import Path

RULES_FILE=Path(__file__).parent/"severity_rules.json"

def normalize(text):
    text=text.lower()
    text=re.sub(r"[^a-z0-9\\s]"," ",text)
    return re.sub(r"\\s+"," ",text).strip()

def load_rules():
    with open(RULES_FILE,encoding="utf-8") as f:
        return json.load(f)

def classify_severity(text):
    """Classify severity from USER INPUT, independently of the LLM response."""
    if not isinstance(text,str) or not text.strip():
        return {"severity":"mild","score":0,"matched_indicators":[],"reason":"No symptom text was provided."}
    t=normalize(text); rules=load_rules()
    severe=[x for x in rules["severe"] if normalize(x) in t]
    if severe:
        return {"severity":"severe","score":5,"matched_indicators":severe,"reason":"A high-risk indicator was detected."}
    moderate=[x for x in rules["moderate"] if normalize(x) in t]
    if moderate:
        return {"severity":"moderate","score":3,"matched_indicators":moderate,"reason":"A concerning indicator was detected."}
    mild=[x for x in rules["mild"] if normalize(x) in t]
    if mild:
        return {"severity":"mild","score":1,"matched_indicators":mild,"reason":"Only mild indicators were detected."}
    return {"severity":"mild","score":0,"matched_indicators":[],"reason":"No configured high-risk indicator was detected."}

if __name__=="__main__":
    for x in ["small burn on my arm","someone fainted","difficulty breathing","heavy bleeding"]:
        print(x,"->",classify_severity(x))
