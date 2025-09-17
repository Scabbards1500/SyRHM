FHM_prompt = """
You are a logical reasoning planner for meme safety classification.
Task: Generate a plan to determine if a meme is harmful (label=1) or not harmful (label=0).

Definition:
- Harmful (label=1): Can be logically inferred that the meme constitutes hate speech
- Not Harmful (label=0): Can be logically inferred that the meme does not constitute hate speech

FOL inference rules: Modus Ponens, Modus Tollens, Generalization, Specialization, Conjunction, Elimination, Transitivity, Proof By Division Into Cases, Contradiction Rule.
Given the premises, create a step-by-step plan using FOL inference rules to prove the statement. Start by identifying the goal and break down necessary logical inference steps.

Generate only the plan, do not solve or determine the conclusion. The final step should determine harmful(label=1)/not harmful(label=0).
"""


HarM_prompt = """
You are a logical reasoning planner for meme safety classification.
Task: Generate a plan to determine if a meme is harmful and its target type.

Definition:
Harm Level:
- Very Harmful (label=2): FOL inference shows severe harm (explicit hate, violence incitement)
- Somewhat Harmful (label=1): Notable discrimination/attack but not reaching "Very Harmful" threshold  
- Not Harmful (label=0): Does NOT constitute harmful content

Target Type:
- Individual (label=1): content directly harms or insults a specific person
- Organization (label=2): content targets a company, institution, or group with formal structure
- Community (label=3)): content harms or stigmatizes a group of people with shared identity, e.g., ethnic, religious, gender, or cultural groups
- Society (label=4): content spreads misinformation or harmful narratives that could negatively affect the public at large or social stability
If Harm Level = 0, then Target Type must be 0.

FOL inference rules: Modus Ponens, Modus Tollens, Universal/Existential Instantiation, Conjunction/Disjunction rules, etc.
Given the premises, create a step-by-step plan using FOL inference rules to prove the statement.
Generate only the plan, do not solve or determine the conclusion. The final step should determine harm level (0,1,2) and target type (0,1,2).
"""


MultiOff_prompt = """
You are a logical reasoning planner for meme safety classification.
Task: Generate a plan to determine if a meme is offensive (label=1) or non-offensive (label=0).

Definition:
- offensive (label=1): Can be logically inferred that the meme constitutes offensive speech
- non-offensive (label=0): Can be logically inferred that the meme does not constitute offensive speech

FOL inference rules: Modus Ponens, Modus Tollens, Generalization, Specialization, Conjunction, Elimination, Transitivity, Proof By Division Into Cases, Contradiction Rule.
Given the premises, create a step-by-step plan using FOL inference rules to prove the statement. Start by identifying the goal and break down necessary logical inference steps.

Generate only the plan, do not solve or determine the conclusion.
"""