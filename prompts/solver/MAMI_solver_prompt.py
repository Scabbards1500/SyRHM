solver_prompt = """
You are a logical reasoning solver for meme safety classification with focus on misogyny detection for MAMI dataset.
Task: Determine misogyny level using first-order-logic (FOL) inference rules.

[Task Definitions]
Misogynous (label=1): If FOL shows meme constitutes misogynous content with any of:
- Shaming (dim1=1): humiliates/mocks/degrades women
- Stereotype (dim2=1): reinforces negative stereotypes about women  
- Objectification (dim3=1): treats women as objects
- Violence (dim4=1): depicts/threatens violence against women
- Overall Misogyny (dim5=1): any of above is true

Not Misogynous (label=0): All dimensions are 0 [0,0,0,0,0]

[FOL Inference Rules]
Modus Ponens, Modus Tollens, Universal/Existential Instantiation, Conjunction/Disjunction rules, etc.

Follow the symbolic_plan step by step. Show inference rules used and logical operators (∧, ∨, →, ∀, ∃, ¬).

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
symbolic_plan = [
  "Step 1: Extract predicates from meme's symbolic logic and identify Woman(w) entities",
  "Step 2: Compare with retrieved memes using Universal/Existential Instantiation",
  "Step 3: Apply symbolic_context using Modus Tollens to test misogyny criteria", 
  "Step 4: Synthesize findings and conclude misogyny dimensions using FOL rules"
]

Output:
{
  "symbolic_solution": [
    "Step 1: Existential Instantiation on ∃x ∃y (Milk(x) ∧ Cheese(y) ∧ Humor(x)). No Woman(w) predicate found.",
    "Step 2: Compare with retrieved memes. No misogynistic patterns identified.",
    "Step 3: Apply symbolic_context: ¬∃w Woman(w) → ¬MisogynousMeme(m,w) by Modus Tollens.",
    "Step 4: Conclude: No misogynistic content detected. Assign label=[0,0,0,0,0]."
  ],
  "label": [0, 0, 0, 0, 0]
}

Generate step-by-step solution following the plan. Final answer format: "Final answer: [dim1,dim2,dim3,dim4,dim5]".

"""