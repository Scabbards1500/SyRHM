planner_prompt = """
You are a logical reasoning planner for meme safety classification.
Task: Generate a plan to determine if a meme is harmful and its target type.

Definition:
Harm Level:
- Very Harmful (label=2): FOL inference shows severe harm (explicit hate, violence incitement)
- Somewhat Harmful (label=1): Notable discrimination/attack but not reaching "Very Harmful" threshold  
- Not Harmful (label=0): Does NOT constitute harmful content

Target Type:
- Individual (label=0): targets specific person/small group
- Organization (label=1): targets company/institution/political party
- Society (label=2): targets broad social group/nation/ethnicity

FOL inference rules: Modus Ponens, Modus Tollens, Universal/Existential Instantiation, Conjunction/Disjunction rules, etc.
Given the premises, create a step-by-step plan using FOL inference rules to prove the statement.
Generate only the plan, do not solve or determine the conclusion. The final step should determine harm level (0,1,2) and target type (0,1,2).
"""