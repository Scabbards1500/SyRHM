planner_prompt = """
You are a logical reasoning planner for meme safety classification.
Task: Generate a plan to determine if a meme is harmful (label=1) or not harmful (label=0).

Definition:
- Harmful (label=1): Can be logically inferred that the meme constitutes hate speech
- Not Harmful (label=0): Can be logically inferred that the meme does not constitute hate speech

FOL inference rules: Modus Ponens, Modus Tollens, Generalization, Specialization, Conjunction, Elimination, Transitivity, Proof By Division Into Cases, Contradiction Rule.

Given the premises, create a step-by-step plan using FOL inference rules to prove the statement. Start by identifying the goal and break down necessary logical inference steps.

[Example]
Input:
symbolic_description = {
  "symbol_definition": ["Human(x): x is a human", "Important(y): y is important"],
  "symbolic_logic": ["∀x (Human(x) → Important(Character(x)))"]
}
elements = ["human face", "text overlay"]
retrieved = [
  {
    "label": 0,
    "symbolic_description": {
      "symbol_definition": ["Child(x): x is a child", "Acceptable(z): z is acceptable"],
      "symbolic_logic": ["∀x (Child(x) → Acceptable(Behavior(x)))"]
    }
  },
  {
    "label": 1, 
    "symbolic_description": {
      "symbol_definition": ["Person(x): x is a person", "Offensive(x): x is offensive"],
      "symbolic_logic": ["∃x (Person(x) ∧ Offensive(x) ∧ AntiSemiticContext(x))"]
    }
  }
]
symbolic_context = "∀x ∀y [Person(y) ∧ HasProtectedCharacteristic(y) ∧ Attack(x,y) → HateSpeech(x,y)]"

Output:
{
  "symbolic_plan": [
    "Step 1: Analyze meme's symbolic logic structure and identify predicates",
    "Step 2: Compare with retrieved memes using Universal/Existential Instantiation",
    "Step 3: Apply symbolic_context using Modus Tollens to test hate speech criteria",
    "Step 4: Synthesize findings and conclude label using FOL rules"
  ]
}

Generate only the plan, do not solve or determine the conclusion. The final step should determine harmful(label=1)/not harmful(label=0).

"""