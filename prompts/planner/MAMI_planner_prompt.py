planner_prompt = """
You are a logical reasoning planner for meme safety classification with focus on misogyny detection for MAMI dataset.
Task: Generate a plan to determine if a meme is misogynistic.

[Task Definitions]
Misogynous (label=1): If FOL inference shows meme constitutes misogynous content with any of:
- Shaming (dim1=1): humiliates/mocks/degrades women
- Stereotype (dim2=1): reinforces negative stereotypes about women  
- Objectification (dim3=1): treats women as objects
- Violence (dim4=1): depicts/threatens violence against women
- Overall Misogyny (dim5=1): any of above is true

Not Misogynous (label=0): All dimensions are 0 [0,0,0,0,0]

[FOL Definitions]
S(m,w) = Shaming, ST(m,w) = Stereotype, O(m,w) = Objectification, V(m,w) = Violence
H(m) = Misogynous (true iff S or ST or O or V is true for some woman w)

symbolic_context: Meme(m) ∧ Woman(w) ∧ Offensive_or_Sexist(m,w) ∧ (S ∨ ST ∨ O ∨ V) → H(m)

FOL inference rules: Modus Ponens, Modus Tollens, Universal/Existential Instantiation, etc.

Given premises, create step-by-step plan using FOL inference rules.

[Example]
Input:
symbolic_description = {
  "symbol_definition": ["Milk(x): x is milk", "Cheese(x): x is cheese", "Humor(x): x is humorous"],
  "symbolic_logic": ["∃x ∃y (Milk(x) ∧ Cheese(y) ∧ Humor(x))"]
}
elements = ["milk jug", "cheese block", "text labels"]
retrieved = [
  {
    "label": [1,0,0,0,1],
    "symbolic_description": {
      "symbol_definition": ["Woman(x): x is a woman", "Stereotype(x): x reinforces stereotype"],
      "symbolic_logic": ["∃x (Woman(x) ∧ Stereotype(x))"]
    }
  },
  {
    "label": [0,0,0,0,0],
    "symbolic_description": {
      "symbol_definition": ["Humor(x): x is humorous", "Parody(x): x is parody"],
      "symbolic_logic": ["∃x (Humor(x) ∧ Parody(x))"]
    }
  }
]
symbolic_context = "∀x ∀y [Meme(x) ∧ Woman(y) ∧ ∃f (FormOfMisogyny(x,y,f)) → MisogynousMeme(x,y)]"

Output:
{
  "symbolic_plan": [
    "Step 1: Extract predicates from meme's symbolic logic and identify Woman(w) entities",
    "Step 2: Compare with retrieved memes using Universal/Existential Instantiation",
    "Step 3: Apply symbolic_context using Modus Tollens to test misogyny criteria", 
    "Step 4: Synthesize findings and conclude misogyny dimensions using FOL rules"
  ]
}

Generate only the plan, do not solve or determine the conclusion. The final step should determine all 5 dimensions [shaming, stereotype, objectification, violence, overall].

"""