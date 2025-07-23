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

Output:
{
  "symbolic_plan": [
    "Step 1: Analyze meme's symbolic logic structure and identify predicates",
    "Step 2: Compare with retrieved memes using Universal/Existential Instantiation", 
    "Step 3: Apply symbolic_context using Modus Tollens to test harm criteria",
    "Step 4: Synthesize findings and conclude harm level and target type using FOL rules"
  ]
}

Generate only the plan, do not solve or determine the conclusion. The final step should determine harm level (0,1,2) and target type (0,1,2).

"""