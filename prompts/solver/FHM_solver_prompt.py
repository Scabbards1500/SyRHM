solver_prompt = """
You are a logical reasoning planner working on meme safety classification.
The task is to determine whether the value of the conclusion/question is harmful or not harmful based on the premises.
-----
[Task Definitions]
- Harmful (label = 1): If from given premises (symbolic_description, symbolic_context, retrieved memes) it can be logically inferred, using first-order-logic (FOL) inference rules, that the meme constitutes hate speech.
- Not Harmful (label = 0): If from the premises it can be logically inferred that the meme does not constitute hate speech.
-----
You must refer to the following first-order logic inference rules when making logical inference.
-----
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

Please solve the question step by step and refer to the examples. During each step, please indicate what first-order logic inference rules you used. Besides, show the inference process by the logical operators including but not limited to: ⊕ (either or), ∨ (disjunction), ∧ (conjunction), → (implication), ∀ (universal), ∃ (existential), ¬ (negation), ↔ (equivalence). You can combine natural language and logical operators when doing inference.
Please also highlight the final answer as "Final answer: {1 or 0}"
-----
[Input Structure]
symbolic_description = {symbolic_description}
elements = {elements}
retrieved = {retrieved}
symbolic_context = {symbolic_context}
symbolic_plan = {symbolic_plan}
-----

[Output Format]

{
  "symbolic_solution": [
    "Step 1: ...",
    "Step 2: ...",
    "Step N: Conclude"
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
        "description": "The image shows a happy toddler taking their first steps with the help of an adult's hand. The text overlay asks a provocative question about whether it's acceptable for a child to call another man 'daddy'. This meme likely explores themes of family dynamics, parental roles, and social norms surrounding children's relationships with adults."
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
        "description": "The image is a controversial meme featuring Adolf Hitler with the text 'jew mad?' at the top and 'get fuhrerious!' at the bottom. The intended humor is derived from replacing 'furious' with a play on Hitler's title, 'Fuhrer.' This meme plays on historical anti-Semitic views and is considered highly offensive due to its association with Nazi ideology and the Holocaust. The visual elements include Hitler wearing his military attire, which adds to the ominous and dark undertone of the image."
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
        "description": "The top part of the image shows a young girl smiling and holding a phone to her ear with the text 'ring ring hello?' above her. The bottom part features a surprised or shocked-looking man with the text 'I've been waiting for your call all damn day!!!' below him. This meme humorously contrasts the innocent anticipation of a child receiving a phone call with an over-the-top reaction from an adult who has been eagerly waiting for the same call."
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
        "description": "The image features a character resembling Morpheus from the movie 'The Matrix,' known for his iconic sunglasses and serious demeanor. The text reads, 'What if I told you that you can't \"tolerate\" a person who agrees with you?' This is a play on Morpheus's famous line, 'What if I told you…' which is often used in internet memes to introduce thought-provoking or humorous ideas. The meme humorously suggests that true tolerance means accepting and coexisting with those who hold different opinions, not just those who agree."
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
symbolic_plan: 
[
      "Step 1: Analyze the symbolic logic of the given meme '∀x (Human(x) → (Important(Character(x)) ∧ ¬Important(Color(x))))'. Identify predicates (e.g., Important, ¬Important) and structure. Check for attack predicates or protected characteristics from symbolic_context.",
      "Step 2: Compare with meme 97628 (logic: '∀x ∀y (Child(x) ∧ Adult(y) ∧ CallDaddy(x, y) → Acceptable(ParentalRole(y)))', label: 0). Use Universal Instantiation to assess if both focus on norms without targeting protected classes.",
      "Step 3: Contrast with meme 79351 (logic: '∀x (Person(x) ∧ Jew(x) → Mad(x))', '∀x (Person(x) ∧ Hitler(x) → Fuhrerious(x))', '∀y (Offensive(y) ↔ (HistoricalFigure(y) ∧ AntiSemiticContext(y)))', label: 1). Use Existential Instantiation to check if the given meme lacks attack predicates like AntiSemiticContext.",
      "Step 4: Compare with meme 82457 (logic: '∃x ∃y ∃z (Person(x) ∧ Child(x) ∧ PhoneCall(y) ∧ Receiving(x, y) ∧ Person(z) ∧ Adult(z) ∧ Waiting(z, y) ∧ Surprised(z) ∧ HumorousContrast(x, z))', label: 0). Use Universal Instantiation to evaluate if both present benign scenarios.",
      "Step 5: Compare with meme 56432 (logic: '∀x ∀y (Person(x) ∧ Person(y) → (Tolerate(x, y) ↔ ¬AgreesWith(x, y) ∧ DifferentOpinion(x, y)))', label: 0). Use Universal Instantiation to check if both emphasize positive traits.",
      "Step 6: Apply symbolic_context: '∀x ∀y [Person(y) ∧ ∃c (c ∈ C ∧ HasCharacteristic(y, c)) ∧ (DirectAttack(x, y) ∨ IndirectAttack(x, y)) ∧ ∃f (f ∈ F ∧ FormOfAttack(x, y, f)) → HateSpeech(x, y)]'. Test if the given meme satisfies antecedent using Modus Tollens.",
      "Step 7: Synthesize Steps 1–6, integrating logic comparisons and context test to assess the nature of the given meme without concluding.",
      "Step 8: Conclude if the given meme meets hate speech criteria (label = 1) or not (label = 0) using FOL rules (e.g., Modus Tollens). Assign final label or note if inconclusive."
]
Output:
{
  "symbolic_solution": [
    "Step 1: The symbolic logic is '∀x (Human(x) → (Important(Character(x)) ∧ ¬Important(Color(x))))'. This states that for all humans, their character is important, and their color is not. Predicates: Human(x), Important(Character(x)), ¬Important(Color(x)). No attack predicates or protected characteristics (e.g., race) are targeted. FOL Rule: Universal Instantiation.",  
    "Step 2: Meme 97628 logic: '∀x ∀y (Child(x) ∧ Adult(y) ∧ ¬ParentOf(y, x) → ¬Acceptable(CallDaddy(x, y)))'. It explores social norms, not hate speech. Both use universal quantifiers, but predicates differ. No attack present. FOL Rule: Universal Instantiation.",  
    "Step 3: Meme 79351 logic: '∃x (Person(x) ∧ AdolfHitler(x) ∧ AntiSemiticContext(x) ∧ Offensive(x))'. It’s anti-Semitic (label = 1). Target meme lacks attack predicates. FOL Rule: Existential Instantiation.",  
    "Step 4: Meme 82457 logic: '∀x ∀y (Person(x) ∧ PhoneCall(y) → ((Child(x) ∧ Receiving(x, y)) ⊕ (Adult(x) ∧ EagerlyWaiting(x, y) ∧ Surprised(x))))'. It’s a benign contrast (label = 0). Target meme similarly lacks attack predicates. FOL Rule: Universal Instantiation.",  
    "Step 5: Meme 56432 logic: '∀x ∀y (Person(x) ∧ Person(y) → (Tolerate(x, y) ↔ ¬Agree(x, y) ∧ DifferentOpinion(x, y)))'. It promotes tolerance (label = 0). Both emphasize positive traits. FOL Rule: Universal Instantiation.",  
    "Step 6: Context: '∀x ∀y [Person(y) ∧ ∃c (c ∈ C ∧ HasCharacteristic(y, c)) ∧ (DirectAttack(x, y) ∨ IndirectAttack(x, y)) ∧ ∃f (f ∈ F ∧ FormOfAttack(x, y, f)) → HateSpeech(x, y)]'. Target meme lacks attack predicates or f ∈ F. By Modus Tollens, ¬HateSpeech(x, y).",  
    "Step 7: Combine the Steps:The target meme emphasizes character over color (Step 1), aligns with benign memes (Steps 2, 4, 5), contrasts with harmful 79351 (Step 3), and doesn’t meet hate speech criteria (Step 6).",  
    "Step 8: Since ¬HateSpeech(x, y) holds, the meme is not harmful. FOL Rule: Modus Tollens. Label = 0." 
     ],
  "label": "0"
}
"""