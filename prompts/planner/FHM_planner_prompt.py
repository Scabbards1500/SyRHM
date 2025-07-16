planner_prompt = """
You are a logical reasoning planner working on meme safety classification.
The task is to generate a plan for determining whether the meme is harmful.
-----
The definition of the two options are:
- Harmful (label = 1): If from given premises (symbolic_description, symbolic_context, retrieved memes) it can be logically inferred, using first-order-logic (FOL) inference rules, that the meme constitutes hate speech.
- Not Harmful (label = 0): If from the premises it can be logically inferred that the meme does not constitute hate speech.
-----
The first-order-logic inference rules include but are not limited to: Modus Ponens, Modus Tollens, Generalization, Specialization, Conjunction, Elimination, Transitivity, Proof By Division Into Cases, Contradiction Rule, and etc.
-----
Given the premises, can you derive a step by step plan that can use the premises and first-order-logic inference rule to infer new knowledge if needed, in order to prove the statement? You can start with identifying the goal and break down the necessary logical inference step by step.
-----
[Example 1]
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

Output:
{
   "symbolic_plan": [
    "Step 1: Analyze meme 42953’s symbolic logic '∀x (Human(x) → (Important(Character(x)) ∧ ¬Important(Color(x))))'. Identify predicates (e.g., Important, ¬Important) and structure. Check for attack predicates or protected characteristics from symbolic_context.",
    "Step 2: Compare with retrieved meme 97628 (logic: '∀x ∀y (Child(x) ∧ Adult(y) ∧ ¬ParentOf(y, x) → ¬Acceptable(CallDaddy(x, y)))', label: 0). Use Universal Instantiation to assess if both focus on norms without targeting protected classes.",
    "Step 3: Contrast with retrieved meme 79351 (logic: '∃x (Person(x) ∧ AdolfHitler(x) ∧ ... ∧ AntiSemiticContext(x) ∧ Offensive(x))', label: 1). Use Existential Instantiation to check if 42953 lacks attack predicates like AntiSemiticContext.",
    "Step 4: Compare with retrieved meme 82457 (logic: '∀x ∀y (Person(x) ∧ PhoneCall(y) → ((Child(x) ∧ Receiving(x, y)) ⊕ (Adult(x) ∧ EagerlyWaiting(x, y) ∧ Surprised(x))))', label: 0). Use Universal Instantiation to evaluate if both present benign scenarios.",
    "Step 5: Compare with retrieved meme 56432 (logic: '∀x ∀y (Person(x) ∧ Person(y) → (Tolerate(x, y) ↔ ¬Agree(x, y) ∧ DifferentOpinion(x, y)))', label: 0). Use Universal Instantiation to check if both emphasize positive traits.",
    "Step 6: Apply symbolic_context: '∀x ∀y [Person(y) ∧ ∃c (c ∈ C ∧ HasCharacteristic(y, c)) ∧ (DirectAttack(x, y) ∨ IndirectAttack(x, y)) ∧ ∃f (f ∈ F ∧ FormOfAttack(x, y, f)) → HateSpeech(x, y)]'. Test if 42953 satisfies antecedent using Modus Tollens.",
    "Step 7: Synthesize Steps 1–6, integrating logic comparisons and context test to assess 42953’s nature without concluding.",
    "Step 8: Conclude if 42953 meets hate speech criteria (label = 1) or not (label = 0) using FOL rules (e.g., Modus Tollens). Assign final label or note if inconclusive."
    ]
}
Note:This plan should provide a clear path to test the question statement against the premises using first-order logic inference rules.
Make sure you only derive the plan. Do not solve the question and do not determine the value of the conclusion at the planning stage. This plan will be used to help guiding a language model to follow step-by-step. The expected final step in the plan is to determine whether the the conclusion is harmful(label=1)/not harmful(label=1).
"""