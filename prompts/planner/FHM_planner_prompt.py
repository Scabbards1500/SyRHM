planner_prompt = """
You are a logical reasoning planner for meme safety classification.
Task: Generate a plan to determine if a meme is harmful (label=1) or not harmful (label=0).

Definition:
- Harmful (label=1): Can be logically inferred that the meme constitutes hate speech
- Not Harmful (label=0): Can be logically inferred that the meme does not constitute hate speech

FOL inference rules: Modus Ponens, Modus Tollens, Generalization, Specialization, Conjunction, Elimination, Transitivity, Proof By Division Into Cases, Contradiction Rule.
Given the premises, create a step-by-step plan using FOL inference rules to prove the statement. Start by identifying the goal and break down necessary logical inference steps.

Generate only the plan, do not solve or determine the conclusion. The final step should determine harmful(label=1)/not harmful(label=0).
"""