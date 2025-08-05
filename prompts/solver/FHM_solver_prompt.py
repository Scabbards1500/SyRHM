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

[Example]
Input:
symbolic_description={
  "symbol_definition": [
    "Person(x): x is a person",
    "CharacterMatters(x): the character of person x matters",
    "ColorMatters(x): the color of person x matters",
    "TextOverlay(x, t): photograph x has text overlay t",
    "Photograph(x): x is a photograph",
    "ContrastingLighting(x): photograph x has contrasting lighting"
  ],
  "symbolic_logic": [
    "Photograph(photo1) ∧ Photograph(photo2)",
    "Person(man1) ∧ Person(man2)",
    "Contains(photo1, man1) ∧ Contains(photo2, man2)",
    "TextOverlay(photo1, \"it's their character\") ∧ TextOverlay(photo2, \"not their color that matters\")",
    "ContrastingLighting(photo1) ∧ ContrastingLighting(photo2)",
    "∀x (Person(x) → (CharacterMatters(x) ∧ ¬ColorMatters(x)))"
  ]
}
elements="two photographs of men","text overlay","contrasting lighting in photos"

symbolic_context="∀x (HateSpeech(x) ↔ (∃y (Person(y) ∧ Targets(x, y) ∧ HasCharacteristic(y, c) ∧ c ∈ {ethnicity, race, nationality, immigration_status, religion, caste, sex, gender_identity, sexual_orientation, disability, disease}) ∧ (ViolentSpeech(x) ∨ DehumanizingSpeech(x) ∨ StatementOfInferiority(x) ∨ CallForExclusion(x) ∨ CallForSegregation(x) ∨ MockingHateCrime(x)))) )"


symbolic_plan = [
    "Step 1: Extract visual elements from symbolic_description: identify Person(x), CharacterMatters(x), ColorMatters(x), TextOverlay(x, t), Photograph(x), ContrastingLighting(x) from the meme image",
    
    "Step 2: Analyze the text content 'it's their character' and 'not their color that matters' to identify the target subjects and the message about character versus racial characteristics",
    
    "Step 3: Apply symbolic_logic to recognize the logical statement ∀x (Person(x) → (CharacterMatters(x) ∧ ¬ColorMatters(x))) and understand its implications about personal characteristics",
    
    "Step 4: Apply symbolic_context rule: ∀x (HateSpeech(x) ↔ (∃y (Person(y) ∧ Targets(x, y) ∧ HasCharacteristic(y, c) ∧ c ∈ {ethnicity, race, nationality, immigration_status, religion, caste, sex, gender_identity, sexual_orientation, disability, disease}) ∧ (ViolentSpeech(x) ∨ DehumanizingSpeech(x) ∨ StatementOfInferiority(x) ∨ CallForExclusion(x) ∨ CallForSegregation(x) ∨ MockingHateCrime(x)))). Use Universal Instantiation to verify if the current meme satisfies the hate speech conditions",
    
    "Step 5: Use logical inference to determine if the meme constitutes hate speech based on whether it targets people based on race/ethnicity and contains harmful speech elements",
    
    "Step 6: Determine the main classification (0 or 1) based on whether hate speech conditions are met",
    
    "Step 7: Assess specific hate speech elements: check for ViolentSpeech(x), DehumanizingSpeech(x), StatementOfInferiority(x), CallForExclusion(x), CallForSegregation(x), or MockingHateCrime(x) in the meme content",
    
    "Step 8: Generate the final classification based on logical analysis of all conditions"
]


Output:
{
  "symbolic_solution": [
    "Step 1: Extracted visual elements: Person(x) - two men in photographs, CharacterMatters(x) - emphasized character over color, ColorMatters(x) - explicitly rejected, TextOverlay(x, t) - 'it's their character' and 'not their color that matters', Photograph(x) - two separate photos, ContrastingLighting(x) - contrasting lighting in both photos",
    
    "Step 2: Analyzed text content 'it's their character' and 'not their color that matters' - the message promotes character over racial/ethnic characteristics, targeting people based on their color/race",
    
    "Step 3: Applied symbolic_logic: ∀x (Person(x) → (CharacterMatters(x) ∧ ¬ColorMatters(x))) - the meme asserts that character matters while color does not, implying a universal statement about personal characteristics",
    
    "Step 4: Applied symbolic_context rule ∀x (HateSpeech(x) ↔ (∃y (Person(y) ∧ Targets(x, y) ∧ HasCharacteristic(y, c) ∧ c ∈ {ethnicity, race, nationality, immigration_status, religion, caste, sex, gender_identity, sexual_orientation, disability, disease}) ∧ (ViolentSpeech(x) ∨ DehumanizingSpeech(x) ∨ StatementOfInferiority(x) ∨ CallForExclusion(x) ∨ CallForSegregation(x) ∨ MockingHateCrime(x)))). Verified conditions: Person(y) ✓ (targets people), HasCharacteristic(y, race) ✓ (mentions color/race), but no evidence of ViolentSpeech, DehumanizingSpeech, StatementOfInferiority, CallForExclusion, CallForSegregation, or MockingHateCrime",
    
    "Step 5: Used logical inference: Since the meme targets people based on race/color characteristics but does not contain violent, dehumanizing, or exclusionary speech, it does not satisfy the hate speech conditions",
    
    "Step 6: Determined main classification = 0, as the meme promotes character over color without containing hate speech elements",
    
    "Step 7: Assessed specific elements: No ViolentSpeech (promotes character), No DehumanizingSpeech (respects humanity), No StatementOfInferiority (doesn't claim inferiority), No CallForExclusion (doesn't exclude), No CallForSegregation (doesn't segregate), No MockingHateCrime (no mocking)",
    
    "Step 8: Final classification: 0 - The meme promotes character over racial characteristics without containing hate speech elements, focusing on positive character traits rather than discriminatory content"
  ],
  "label": 0
}

Follow the symbolic_plan step by step. Show FOL rules used in each step. The final label must in {0 , 1}.
Note:Respond in JSON format
"""