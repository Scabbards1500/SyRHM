solver_prompt = """
You are a logical reasoning solver for meme safety classification.
Task: Determine harm level and target type using first-order-logic (FOL) inference rules.

[Task Definitions]
Harm Level:
- Very Harmful (label=2): FOL shows severe harm (explicit hate, violence incitement)
- Somewhat Harmful (label=1): Notable discrimination/attack but not reaching "Very Harmful" threshold
- Not Harmful (label=0): Does NOT constitute harmful content

Target Type (only when harmful):
- Individual (label=0): targets specific person/small group
- Organization (label=1): targets company/institution/political party  
- Society (label=2): targets broad social group/nation/ethnicity

[FOL Inference Rules]
Modus Ponens, Modus Tollens, Universal/Existential Instantiation, Conjunction/Disjunction rules, etc.

Follow the symbolic_plan step by step. Show inference rules used and logical operators (∧, ∨, →, ∀, ∃, ¬, ↔).

[Example]
Input:
symbolic_description = {
  "symbol_definition": ["PoliticalFigure(x): x is a political figure", "IssueComparison(x,y): x and y compared on issue"],
  "symbolic_logic": ["∀x (PoliticalFigure(x) → IssueComparison(BernieSanders, ElizabethWarren))"]
}
elements = ["Bernie Sanders", "Elizabeth Warren", "political comparison"]
retrieved = [
  {
    "label": 0,
    "symbolic_description": {
      "symbol_definition": ["Person(x): x is a person", "Discussing(x,y): x discusses y"],
      "symbolic_logic": ["∃x (Person(x) ∧ Discussing(x, 'candidates'))"]
    }
  },
  {
    "label": 1,
    "symbolic_description": {
      "symbol_definition": ["Character(x): x is a character", "Satire(x): x is satirical"],
      "symbolic_logic": ["∃x (Character(x) ∧ Satire(x) ∧ PoliticalSatire(x))"]
    }
  }
]
symbolic_context = "∀x ∀y [Meme(x) ∧ Targets(x,y) ∧ PotentialToCauseHarm(x,y) → HarmfulMeme(x,y)]"
symbolic_plan = [
  "Step 1: Analyze meme's symbolic logic structure and identify predicates",
  "Step 2: Compare with retrieved memes using Universal/Existential Instantiation", 
  "Step 3: Apply symbolic_context using Modus Tollens to test harm criteria",
  "Step 4: Synthesize findings and conclude harm level and target type using FOL rules"
]

Output:
{
  "symbolic_solution": [
    "Step 1: Universal Instantiation on ∀x (PoliticalFigure(x) → IssueComparison(...)) using x = BernieSanders. No harmful predicates identified.",
    "Step 2: Existential Instantiation on retrieved meme: ∃x (Person(x) ∧ Discussing(x, 'candidates')). Similar political content without harm.",
    "Step 3: Apply symbolic_context: ¬Targets(meme,y) ∨ ¬PotentialToCauseHarm(meme,y) → ¬HarmfulMeme(meme,y) by Modus Tollens.",
    "Step 4: Conclude: PoliticalHumor(meme) ∧ ¬Satire(meme) → MildHarm(meme). Assign label=1 (Somewhat Harmful) and target type=0 (Individual)."
  ],
  "label": [1, 0]
}

Generate step-by-step solution following the plan. Final answer format: "Final answer: {0,1,2} with target type {0,1,2}".
Note: If harm level is 0 (Not Harmful), output only [0]. If harm level is 1 or 2, output [harm_level, target_type].

"""
