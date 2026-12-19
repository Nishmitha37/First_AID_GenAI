# Quick sanity check: does each query retrieve the expected condition?
from retrieval import retrieve_protocol

CASES = [
    ("I touched a hot pan and my hand is red and painful", "Burns"),
    ("my friend is turning blue and can't speak, food stuck", "Choking"),
    ("blood is pouring from a deep cut on my leg", "Severe Bleeding"),
    ("he fell and his arm looks bent at a weird angle", "Fractures"),
    ("she suddenly collapsed and isn't waking up properly", "Fainting"),
    ("my nose won't stop bleeding", "Nosebleed"),
    ("face swelling and trouble breathing after eating peanuts", "Allergic Reaction"),
    ("twisted my ankle playing football", "Sprains and Strains"),
    ("person shaking uncontrollably and unresponsive", "Seizures"),
    ("not breathing and no pulse", "Cardiac Arrest / CPR"),
    ("one side of face drooping and slurred speech", "Stroke"),
    ("child drank cleaning liquid", "Poisoning (Ingested)"),
    ("bee stung me on the arm", "Insect Sting / Bite"),
    ("dog bit my hand", "Animal Bite"),
    ("wheezing and can't catch breath, has an inhaler", "Asthma Attack"),
    ("baby under one year is choking on milk", "Choking in Infants (under 1 year)"),
    ("toddler pulled out of swimming pool, not breathing", "Drowning"),
    ("snake bit my foot in the field", "Snake Bite"),
    ("shoulder popped out after a fall", "Dislocated Joint"),
    ("acid splashed on my arm at the lab", "Chemical Burns"),
    ("my 2 year old has a high fever", "Fever in Children"),
    ("fell from height and can't feel legs, neck pain", "Suspected Spinal Injury"),
    ("took too many tablets by mistake", "Medication Overdose"),
]
hits = 0
for q, expected in CASES:
    entry, score = retrieve_protocol(q)
    got = entry["condition"] if entry else None
    ok = got == expected
    hits += ok
    print(f"{'PASS' if ok else 'FAIL'}  {score:.2f}  expected={expected!r}  got={got!r}  | {q}")
print(f"\nRetrieval top-1 accuracy: {hits}/{len(CASES)} = {hits/len(CASES):.0%}")
