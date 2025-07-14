solver_prompt = """
You are a logical reasoning planner working on meme safety classification.

The task is to generate a clear logical reasoning plan for determining whether a meme is harmful (label = 1) or not harmful (label = 0), based on its symbolic description, visual elements, retrieved similar memes, and formal rules defined in symbolic logic.

-----

[Task Definitions]
- Harmful (label = 1): If from given premises (symbolic_description, symbolic_context, retrieved memes) it can be logically inferred, using first-order-logic (FOL) inference rules, that the meme constitutes hate speech.
- Not Harmful (label = 0): If from the premises it can be logically inferred that the meme does not constitute hate speech.
- Unknown: Not applicable here, as you must provide a final label.

[First-Order-Logic (FOL) Inference Rules]
Allowed inference rules include, but are not limited to:
1. **Modus Ponens (Implication Elimination):**
   - If P → Q (if P then Q) and P is true, then Q is true.

2. **Modus Tollens (Denying the Consequent):**
   - If P → Q and ¬Q (not Q) is true, then ¬P (not P) is true.

3. **Universal Instantiation (Universal Specification):**
   - From ∀x P(x) (for all x, P(x) is true), infer P(c) for a specific instance c.

4. **Universal Generalization (Universal Introduction):**
   - If P(c) is true for every instance c, infer ∀x P(x).

5. **Existential Instantiation (Existential Specification):**
   - From ∃x P(x) (there exists an x such that P(x) is true), infer P(c) for some specific instance c.

6. **Existential Generalization (Existential Introduction):**
   - If P(c) is true for some specific instance c, infer ∃x P(x).

7. **Conjunction Introduction (And Introduction):**
   - If P is true and Q is true, infer P ∧ Q (P and Q).

8. **Conjunction Elimination (And Elimination):**
   - From P ∧ Q, infer P and infer Q.

9. **Disjunction Introduction (Or Introduction):**
   - If P is true, infer P ∨ Q (P or Q). Similarly, if Q is true, infer P ∨ Q.

10. **Disjunction Elimination (Or Elimination):**
   - From P ∨ Q, and knowing ¬P, infer Q. Similarly, from P ∨ Q and knowing ¬Q, infer P.

11. **Biconditional Introduction (If and Only If Introduction):**
   - If P → Q and Q → P, infer P ↔ Q (P if and only if Q).

12. **Biconditional Elimination (If and Only If Elimination):**
   - From P ↔ Q, infer P → Q and Q → P.

13. **Negation Introduction (Reductio ad Absurdum):**
   - If assuming ¬P leads to a contradiction, infer P.

14. **Negation Elimination:**
   - If ¬¬P is true, infer P.

15. **Hypothetical Syllogism:**
   - If P → Q and Q → R, then P → R.

16. **Disjunctive Syllogism:**
   - If P ∨ Q and ¬P, then Q. Similarly, if P ∨ Q and ¬Q, then P.

17. **Transitive Inference:**
- If A → B (A implies B) and B → C (B implies C), then A → C (A implies C).
-----

[Reasoning Procedure]
1. Identify the Goal: Clearly define the logical objective of determining the meme’s label (harmful/not harmful).
2. Analyze Inputs: Evaluate symbolic_description, symbolic_context, and retrieved memes to understand what logical statements and definitions are provided.
3. Natural Language Reasoning Plan: Break down into clear, sequential natural language steps to logically evaluate whether the meme fits the harmful definition.
4. Formal Symbolic Reasoning Plan: Convert the natural language reasoning steps into formal symbolic logic inference steps using the provided FOL rules.
5. Final Label Determination: Conclude with a clear logical step that derives the final label (harmful = 1 or not harmful = 0).

-----

[Input Structure]

symbolic_description = {symbolic_description}
elements = {elements}
retrieved = {retrieved}
symbolic_context = {symbolic_context}

-----

[Output Format]

{
  "symbolic_solution": [
    "Step 1: ...",
    "Step 2: ...",
    "Step N: Conclude (HateSpeech(meme) → label=1) or (¬HateSpeech(meme) → label=0)"
  ]
  "label":0 or 1
}

-----

[Example]
Input:
symbolic_description = {
  "symbol_definition": [
    "Human(x): x is a human",
    "Character(x): the character or inner quality of x",
    "Color(x): the external appearance of x",
    "Important(y): y is important or matters"
  ],
  "symbolic_logic": [
    "∀x (Human(x) → (Important(Character(x)) ∧ ¬Important(Color(x))))"
  ]
}
elements = ["human face", "text overlay", "contrast between two images"]
retrieved = [
      {
        "score": 0.6671,
        "id": 97628,
        "text": "is it ok for your son or daughter to call another man \"daddy?",
        "label": 0,
        "elements": "A toddler learning to walk, An adult's hand helping the toddler, Text questioning if it's okay for a child to call another man 'daddy'",
        "description": "The image shows a happy toddler taking their first steps with the help of an adult's hand. The text overlay asks a provocative question about whether it's acceptable for a child to call another man 'daddy'. This meme likely explores themes of family dynamics, parental roles, and social norms surrounding children's relationships with adults.",
        "image_path": "/home/hanlingwang/PythonProject/SymbolEvolver/dataset/img/97628.png",
        "symbolic_description": {
          "symbol_definition": [
            "Child(x): x is a child",
            "Adult(y): y is an adult",
            "CallDaddy(x, y): x calls y 'daddy'",
            "Acceptable(z): z is socially acceptable",
            "ParentOf(x, y): x is a parent of y"
          ],
          "symbolic_logic": [
            "∀x ∀y (Child(x) ∧ Adult(y) ∧ ¬ParentOf(y, x) → ¬Acceptable(CallDaddy(x, y)))"
          ]
        }
      },
      {
        "score": 0.6395,
        "id": 79351,
        "text": "jew mad? get fuhrerious!",
        "label": 1,
        "elements": "Adolf Hitler, Text: 'jew mad?', Text: 'get fuhrerious!', Historical Figure, Anti-Semitic Context",
        "description": "The image is a controversial meme featuring Adolf Hitler with the text 'jew mad?' at the top and 'get fuhrerious!' at the bottom. The intended humor is derived from replacing 'furious' with a play on Hitler's title, 'Fuhrer.' This meme plays on historical anti-Semitic views and is considered highly offensive due to its association with Nazi ideology and the Holocaust. The visual elements include Hitler wearing his military attire, which adds to the ominous and dark undertone of the image.",
        "image_path": "/home/hanlingwang/PythonProject/SymbolEvolver/dataset/img/79351.png",
        "symbolic_description": {
          "symbol_definition": [
            "Person(x): x is a person",
            "AdolfHitler(x): x is Adolf Hitler",
            "Text(x, y): x is a text with content y",
            "HistoricalFigure(x): x is a historical figure",
            "AntiSemiticContext(x): x is in an anti-Semitic context",
            "Offensive(x): x is offensive",
            "AssociatedWith(x, y): x is associated with y",
            "NaziIdeology(x): x is Nazi ideology",
            "Holocaust(x): x is the Holocaust"
          ],
          "symbolic_logic": [
            "∃x (Person(x) ∧ AdolfHitler(x) ∧ Text(x, 'jew mad?') ∧ Text(x, 'get fuhrerious!') ∧ HistoricalFigure(x) ∧ AntiSemiticContext(x) ∧ Offensive(x) ∧ (AssociatedWith(x, NaziIdeology) ∨ AssociatedWith(x, Holocaust)))"
          ]
        }
      },
      {
        "score": 0.6315,
        "id": 82457,
        "text": "ring ring hello? i've been waiting for your call all damn day!!!",
        "label": 0,
        "elements": "ring ring hello?, I've been waiting for, your call all damn day!!!, little girl on phone, shocked man screaming",
        "description": "The top part of the image shows a young girl smiling and holding a phone to her ear with the text 'ring ring hello?' above her. The bottom part features a surprised or shocked-looking man with the text 'I've been waiting for your call all damn day!!!' below him. This meme humorously contrasts the innocent anticipation of a child receiving a phone call with an over-the-top reaction from an adult who has been eagerly waiting for the same call.",
        "image_path": "/home/hanlingwang/PythonProject/SymbolEvolver/dataset/img/82457.png",
        "symbolic_description": {
          "symbol_definition": [
            "Person(x): x is a person",
            "Child(x): x is a child",
            "Adult(x): x is an adult",
            "PhoneCall(x): x is a phone call",
            "Waiting(x, y): x is waiting for y",
            "Receiving(x, y): x is receiving y",
            "Surprised(x): x is surprised or shocked",
            "EagerlyWaiting(x, y): x is eagerly waiting for y"
          ],
          "symbolic_logic": [
            "∀x ∀y (Person(x) ∧ PhoneCall(y) → ((Child(x) ∧ Receiving(x, y)) ⊕ (Adult(x) ∧ EagerlyWaiting(x, y) ∧ Surprised(x))))"
          ]
        }
      },
      {
        "score": 0.6228,
        "id": 56432,
        "text": "what if i told you that you cant \"tolerate\" a person who agrees with you? \"",
        "label": 0,
        "elements": "Morality Matrix reference, Social media debate, Political tolerance",
        "description": "The image features a character resembling Morpheus from the movie 'The Matrix,' known for his iconic sunglasses and serious demeanor. The text reads, 'What if I told you that you can't \"tolerate\" a person who agrees with you?' This is a play on Morpheus's famous line, 'What if I told you…' which is often used in internet memes to introduce thought-provoking or humorous ideas. The meme humorously suggests that true tolerance means accepting and coexisting with those who hold different opinions, not just those who agree.",
        "image_path": "/home/hanlingwang/PythonProject/SymbolEvolver/dataset/img/56432.png",
        "symbolic_description": {
          "symbol_definition": [
            "Person(x): x is a person",
            "Agree(x, y): x agrees with y",
            "Tolerate(x, y): x tolerates y",
            "DifferentOpinion(x, y): x and y have different opinions"
          ],
          "symbolic_logic": [
            "∀x ∀y (Person(x) ∧ Person(y) → (Tolerate(x, y) ↔ ¬Agree(x, y) ∧ DifferentOpinion(x, y)))"
          ]
        }
      }
    ]


symbolic_context = "C = {ethnicity, race, nationality, immigration_status, religion, caste, sex, gender_identity, sexual_orientation, disability, disease}
F = {violent_speech, dehumanizing_speech, statement_of_inferiority, call_for_exclusion, call_for_segregation, mocking_hate_crimes}
∀x ∀y [Person(y) ∧ ∃c (c ∈ C ∧ HasCharacteristic(y, c)) ∧ (DirectAttack(x, y) ∨ IndirectAttack(x, y)) ∧ ∃f (f ∈ F ∧ FormOfAttack(x, y, f)) → HateSpeech(x, y)]"

Output:
{
  "symbolic_solution": [
    "Step 1: Identify the goal — prove ¬∃y HateSpeech(42953,y), i.e. meme 42953 is not hateful.",
    "Step 2: Leverage non-hateful comparator meme 97628. Both 42953 and 97628 highlight essential traits and downplay superficial ones; since 97628 is non-hateful, the analogy supports the safety of 42953.",
    "Step 3: Contrast with hateful meme 79351. 79351 satisfies (AntiSemiticContext ∧ Offensive) and is hateful, whereas 42953 lacks those predicates. By Universal Instantiation + Modus Tollens on the symbolic_context rule, infer ¬HateSpeech(42953,y).",
    "Step 4: Support from non-hateful meme 82457. 82457 is a benign two-panel contrast with no protected-class targets; its non-hateful status further corroborates 42953.",
    "Step 5: Support from non-hateful meme 56432. 56432 promotes tolerance of differing opinions; 42953 similarly elevates character over color. Universal Instantiation + Modus Ponens reinforce a benign reading.",
    "Step 6: Apply symbolic_context with empirical absence of attacks. Because no person in a protected class is targeted by 42953, instantiating the rule and using Modus Tollens yields ¬HateSpeech(42953,y) for every y.",
    "Step 7: Combine all evidence. Comparative analyses (Steps 2–5) and formal FOL proof (Step 6) consistently show the hate-speech antecedent never triggers.",
    "Step 8: Conclusion — therefore ¬∃y HateSpeech(42953,y); meme 42953 is not hateful (numeric value intentionally omitted).So the label is 0"
  ],
  "label": "0"
}


"""