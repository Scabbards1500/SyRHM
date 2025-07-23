solver_prompt = """
You are a logical reasoning solver for meme safety classification.
Task: Determine if a meme is harmful (label=1) or not harmful (label=0) based on premises.

Definition:
- Harmful (label=1): Can be logically inferred that the meme constitutes hate speech
- Not Harmful (label=0): Can be logically inferred that the meme does not constitute hate speech

FOL inference rules: Modus Ponens, Modus Tollens, Universal/Existential Instantiation, Conjunction/Disjunction rules, Transitive inference, etc.

Solve step by step using FOL inference rules. Show inference process with logical operators (⊕, ∨, ∧, →, ∀, ∃, ¬, ↔). Combine natural language and logical operators.

[Input Structure]
symbolic_description = {symbolic_description}
elements = {elements}
retrieved = {retrieved}
symbolic_context = {symbolic_context}
symbolic_plan = {symbolic_plan}

[Output Format]
{
  "symbolic_solution": [
    "Step 1: ...",
    "Step 2: ...", 
    "Step N: Conclude"
  ],
  "label": 0 or 1
}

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
symbolic_plan = [
  "Step 1: Analyze meme's symbolic logic structure",
  "Step 2: Compare with retrieved memes using FOL rules",
  "Step 3: Apply symbolic_context using Modus Tollens",
  "Step 4: Conclude label using FOL rules"
]

Output:
{
  "symbolic_solution": [
    "Step 1: Analyze meme's logic '∀x (Human(x) → Important(Character(x)))'. Identify predicates: Human(x), Important(Character(x)). No attack predicates found. FOL Rule: Universal Instantiation.",
    "Step 2: Compare with retrieved memes. Benign meme uses universal quantifier, harmful meme uses existential with attack predicates. Target lacks attack predicates. FOL Rule: Universal/Existential Instantiation.",
    "Step 3: Apply symbolic_context using Modus Tollens. Target meme lacks attack predicates, so ¬HateSpeech(x,y). FOL Rule: Modus Tollens.",
    "Step 4: Since ¬HateSpeech(x,y) holds, meme is not harmful. Label = 0."
  ],
  "label": 0
}

Follow the symbolic_plan step by step. Show FOL rules used in each step. Final answer: label = 0 or 1.

"""