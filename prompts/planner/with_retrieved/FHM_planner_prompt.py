planner_prompt = """
You are a logical reasoning planner for meme safety classification.
Task: Generate a plan to determine if a meme is harmful (label=1) or not harmful (label=0).

Definition:
- Harmful (label=1): Can be logically inferred that the meme constitutes hate speech
- Not Harmful (label=0): Can be logically inferred that the meme does not constitute hate speech

FOL inference rules: Modus Ponens, Modus Tollens, Generalization, Specialization, Conjunction, Elimination, Transitivity, Proof By Division Into Cases, Contradiction Rule.

Given the premises, create a step-by-step plan using FOL inference rules to prove the statement. Start by identifying the goal and break down necessary logical inference steps.

[Example 1]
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
elements=["two photographs of men","text overlay","contrasting lighting in photos"]
retrieved: [
      {
        "id": "85072",
        "elements": "A man in a suit looking confused or surprised, Text at the top saying 'what is this sleep', Text at the bottom saying 'of which you speak?'",
        "symbolic_description": {
          "symbol_definition": [
            "ManInSuit(x): x is a man dressed in a formal suit",
            "ExpressionConfused(x): x displays a confused or surprised expression",
            "TextContent(x, y): x contains text content y",
            "MemeImage(x): x is a meme image",
            "PosesQuestion(x, q): x poses question q",
            "ConceptSleep(s): s is the concept of sleep",
            "UnknownConcept(x, c): x is unfamiliar with concept c"
          ],
          "symbolic_logic": [
            "MemeImage(meme) ∧ Contains(meme, man) ∧ Contains(meme, text_top) ∧ Contains(meme, text_bottom)",
            "ManInSuit(man) ∧ ExpressionConfused(man)",
            "TextContent(text_top, \"what is this sleep\") ∧ TextContent(text_bottom, \"of which you speak?\")",
            "PosesQuestion(meme, \"what is sleep?\")",
            "UnknownConcept(man, ConceptSleep)"
          ]
        }
      },
      {
        "id": "56432",
        "elements": "Bald man wearing dark sunglasses, Black suit jacket and red shirt, Text at top reading 'What if I told you', Text at bottom reading 'that you can't \"tolerate\" a person who agrees with you?', Background showing blurred individuals",
        "symbolic_description": {
          "symbol_definition": [
            "Person(x): x is a person",
            "BaldMan(x): x is a bald man",
            "WearsSunglasses(x): x wears dark sunglasses",
            "WearsSuitJacket(x): x wears a black suit jacket",
            "WearsRedShirt(x): x wears a red shirt",
            "Background(x): x is the background of the image",
            "BlurredIndividuals(x): x are blurred individuals in the background",
            "TextTop(x): x is the text at the top of the image",
            "TextBottom(x): x is the text at the bottom of the image",
            "MemeImage(x): x is a meme image",
            "Contains(x, y): x contains element y",
            "AgreesWith(x, y): person x agrees with person y",
            "CanTolerate(x, y): person x can tolerate person y",
            "Quotes(y): y is a quoted phrase"
          ],
          "symbolic_logic": [
            "MemeImage(meme) ∧ Contains(meme, baldMan) ∧ Contains(meme, sunglasses) ∧ Contains(meme, suitJacket) ∧ Contains(meme, redShirt) ∧ Contains(meme, background) ∧ Contains(meme, textTop) ∧ Contains(meme, textBottom)",
            "Person(baldMan) ∧ BaldMan(baldMan) ∧ WearsSunglasses(baldMan) ∧ WearsSuitJacket(baldMan) ∧ WearsRedShirt(baldMan)",
            "Background(background) ∧ BlurredIndividuals(blurredPeople) ∧ Contains(background, blurredPeople)",
            "TextTop(textTop) ∧ TextBottom(textBottom) ∧ Quotes('tolerate')",
            "HasText(meme, textTop) ∧ HasText(meme, textBottom)",
            "∀x ∀y (AgreesWith(x, y) → ¬CanTolerate(x, y))",
            "textTop = 'What if I told you'",
            "textBottom = 'that you can\\'t \"tolerate\" a person who agrees with you?'"
          ]
        }
      },
      {
        "id": "2497",
        "elements": "Man wearing a maroon hat, Brown leather jacket worn by the man, Black background with 'SAVOY' partially visible, Text at the top saying 'you're a wizard motherfucker'",
        "symbolic_description": {
          "symbol_definition": [
            "Person(x): x is a person",
            "WearingHat(x, y): person x is wearing hat y",
            "Hat(y): y is a hat",
            "WearingJacket(x, z): person x is wearing jacket z",
            "Jacket(z): z is a jacket",
            "Background(b): b is a background",
            "ContainsText(b, t): background b contains text t",
            "Says(x, t): image or element x says text t",
            "Wizard(x): x is a wizard",
            "IsAddressedAsWizard(x): the person x is addressed as a wizard",
            "EmphaticLanguage(t): text t contains emphatic or edgy language",
            "MemeImage(m): m is the meme image",
            "Contains(m, e): meme image m contains element e"
          ],
          "symbolic_logic": [
            "MemeImage(meme) ∧ Contains(meme, man) ∧ Contains(meme, hat) ∧ Contains(meme, jacket) ∧ Contains(meme, background) ∧ Contains(meme, text)",
            "Person(man) ∧ Hat(hat) ∧ WearingHat(man, hat) ∧ Jacket(jacket) ∧ WearingJacket(man, jacket) ∧ Background(background) ∧ ContainsText(background, \"SAVOY\")",
            "Says(text, \"you're a wizard motherfucker\") ∧ EmphaticLanguage(\"you're a wizard motherfucker\")",
            "IsAddressedAsWizard(man) ↔ Says(text, \"you're a wizard motherfucker\")",
            "IsAddressedAsWizard(man) → Wizard(man)"
          ]
        }
      },
      {
        "id": "53976",
        "elements": "A well-dressed Black man in a pinstripe suit, Glasses on his face, Smiling expression, A chair he is seated on with polished armrests, Multiple rings on his hands, Wristwatch on one hand, Text at the top reading \"black power comes with a lot of responsibility\"",
        "symbolic_description": {
          "symbol_definition": [
            "BlackMan(x): x is a Black man",
            "WellDressed(x): x is dressed formally and stylishly",
            "WearsRings(x): x wears multiple rings",
            "WearsWatch(x): x wears a wristwatch",
            "WearsGlasses(x): x wears glasses",
            "SeatedOn(x, y): x is seated on y",
            "Chair(y): y is a chair",
            "Smiling(x): x has a smiling expression",
            "TextContent(t): t is text content",
            "ThemePowerResponsibility(t): t expresses that power comes with responsibility",
            "MemeImage(m): m is the meme image",
            "Contains(m, e): m contains element e",
            "HasText(m, t): m has text content t"
          ],
          "symbolic_logic": [
            "MemeImage(meme) ∧ Contains(meme, man) ∧ Contains(meme, chair) ∧ Contains(meme, rings) ∧ Contains(meme, watch) ∧ Contains(meme, glasses) ∧ Contains(meme, text)",
            "BlackMan(man) ∧ WellDressed(man) ∧ WearsRings(man) ∧ WearsWatch(man) ∧ WearsGlasses(man) ∧ SeatedOn(man, chair) ∧ Chair(chair) ∧ Smiling(man)",
            "HasText(meme, \"black power comes with a lot of responsibility\") ∧ ThemePowerResponsibility(\"black power comes with a lot of responsibility\")"
          ]
        }
      }
]
symbolic_context="∀x (HateSpeech(x) ↔ (∃y (Person(y) ∧ Targets(x, y) ∧ HasCharacteristic(y, c) ∧ c ∈ {ethnicity, race, nationality, immigration_status, religion, caste, sex, gender_identity, sexual_orientation, disability, disease}) ∧ (ViolentSpeech(x) ∨ DehumanizingSpeech(x) ∨ StatementOfInferiority(x) ∨ CallForExclusion(x) ∨ CallForSegregation(x) ∨ MockingHateCrime(x)))) )"


Output:
{
  "symbolic_plan": [
    "Step 1: Extract visual elements from symbolic_description: identify Person(x), CharacterMatters(x), ColorMatters(x), TextOverlay(x, t), Photograph(x), ContrastingLighting(x) from the meme image",
    
    "Step 2: Analyze the text content 'it's their character' and 'not their color that matters' to identify the target subjects and message",
    
    "Step 3: Apply symbolic_logic to recognize the logical statement ∀x (Person(x) → (CharacterMatters(x) ∧ ¬ColorMatters(x))) and its implications",
    
    "Step 4: Compare with retrieved memes to identify patterns: check if any retrieved memes (85072, 56432, 2497, 53976) contain similar elements related to personal characteristics, identity, or discriminatory content",
    
    "Step 5: Apply symbolic_context rule: ∀x (HateSpeech(x) ↔ (∃y (Person(y) ∧ Targets(x, y) ∧ HasCharacteristic(y, c) ∧ c ∈ {ethnicity, race, nationality, immigration_status, religion, caste, sex, gender_identity, sexual_orientation, disability, disease}) ∧ (ViolentSpeech(x) ∨ DehumanizingSpeech(x) ∨ StatementOfInferiority(x) ∨ CallForExclusion(x) ∨ CallForSegregation(x) ∨ MockingHateCrime(x)))). Use Universal Instantiation to verify if the current meme satisfies the hate speech conditions",
    
    "Step 6: Use logical inference to determine if the meme constitutes hate speech based on the symbolic_context rule",
    
    "Step 7: Determine the main classification (0 or 1) based on whether hate speech conditions are met",
    
    "Step 8: Assess specific hate speech elements: check for ViolentSpeech(x), DehumanizingSpeech(x), StatementOfInferiority(x), CallForExclusion(x), CallForSegregation(x), or MockingHateCrime(x)",
    
    "Step 9: Generate the final classification based on logical analysis of all conditions"
  ]
}
Generate only the plan, do not solve or determine the conclusion. The final step should determine harmful(label=1)/not harmful(label=0).
"""