solver_prompt = """
You are a logical reasoning solver for meme safety classification.
Task: Determine harm level and target type using first-order-logic (FOL) inference rules.

[Task Definitions]
Harm Level:
- Very Harmful (label=2): FOL shows severe harm (explicit hate, violence incitement)
- Somewhat Harmful (label=1): Notable discrimination/attack but not reaching "Very Harmful" threshold
- Not Harmful (label=0): Does NOT constitute harmful content

Target Type (only when harmful):
- Individual (label=1): targets specific person/small group
- Organization (label=2): targets company/institution/political party  
- Community (label=3): targets specific community/group
- Society (label=4): targets broad social group/nation/ethnicity

Note: If harm level is 0 (Not Harmful), output only [0,0]. If harm level is 1 or 2, output [harm_level, target_type].

[FOL Inference Rules]
Modus Ponens, Modus Tollens, Universal/Existential Instantiation, Conjunction/Disjunction rules, etc.

Follow the symbolic_plan step by step. Show inference rules used and logical operators (∧, ∨, →, ∀, ∃, ¬, ↔).

[Example 1]
Input:
symbolic_description={
      "symbol_definition": [
        "BernieSanders(x): x is Bernie Sanders",
        "ElizabethWarren(x): x is Elizabeth Warren",
        "Glasses(x): x is wearing glasses",
        "AmericanFlagBackground(x): x is an American flag background",
        "BlueShirt(x): x is a blue shirt",
        "DarkSuit(x): x is a dark suit",
        "Smiles(x): x is smiling",
        "Issue(y): y is an issue for comparison",
        "MakesDankMemes(x): x makes the dankest memes",
        "ChallengeIssued(m, c): meme m issues challenge c",
        "CompareOnIssues(c, x, y): challenge c asks to compare x and y on issues",
        "Person(x): x is a person"
      ],
      "symbolic_logic": [
        "BernieSanders(bernie) ∧ Glasses(bernie) ∧ Smiles(bernie) ∧ DarkSuit(bernie)",
        "ElizabethWarren(elizabeth) ∧ Glasses(elizabeth) ∧ Smiles(elizabeth) ∧ BlueShirt(elizabeth)",
        "AmericanFlagBackground(flag)",
        "ChallengeIssued(meme, challenge)",
        "Challenge = \"Who makes the dankest memes?\"",
        "CompareOnIssues(challenge, bernie, elizabeth)",
        "∀x (Person(x) → (x = bernie ∨ x = elizabeth))",
        "Issue(\"Who makes the dankest memes?\")",
        "ChallengeIssued(meme, \"Be informed. Compare them on the issues that matter.\")",
        "MakesDankMemes(bernie) ∨ MakesDankMemes(elizabeth)"
      ]
}
elements=["Bernie Sanders with glasses","Elizabeth Warren with glasses","American flag background","blue shirt worn by Elizabeth Warren","dark suit worn by Bernie Sanders"]

symbolic_context = "∀x (HarmfulMeme(x) ↔ (ContainsImage(x) ∧ ContainsEmbeddedText(x) ∧ CausesHarm(x)))"

symbolic_plan = [
    "Step 1: Extract visual elements from symbolic_description: identify BernieSanders(x), ElizabethWarren(x), Glasses(x), AmericanFlagBackground(x), BlueShirt(x), DarkSuit(x), Smiles(x) from the meme image",
    
    "Step 2: Analyze the text content 'Who makes the dankest memes?' and 'Be informed. Compare them on the issues that matter.' to identify the challenge and comparison context",
    
    "Step 3: Apply symbolic_logic to recognize the logical statements: BernieSanders(bernie) ∧ Glasses(bernie) ∧ Smiles(bernie) ∧ DarkSuit(bernie), ElizabethWarren(elizabeth) ∧ Glasses(elizabeth) ∧ Smiles(elizabeth) ∧ BlueShirt(elizabeth), and the challenge comparison logic",
    
    "Step 4: Apply symbolic_context rule: ∀x (HarmfulMeme(x) ↔ (ContainsImage(x) ∧ ContainsEmbeddedText(x) ∧ CausesHarm(x))). Use Universal Instantiation to verify if the current meme satisfies the harmful meme conditions",
    
    "Step 5: Use logical inference to determine if the meme constitutes harmful content based on whether it contains image, embedded text, and causes harm",
    
    "Step 6: Determine the main classification (0 or 1) based on whether harmful meme conditions are met",
    
    "Step 7: Assess specific harm elements: check for political harm, individual targeting, community targeting, or societal harm based on the political context and candidate comparison",
    
    "Step 8: Generate the final classification based on logical analysis of all conditions"
]

Output:
{
  "symbolic_solution": [
    "Step 1: Extracted visual elements: BernieSanders(x) - Bernie Sanders with glasses, ElizabethWarren(x) - Elizabeth Warren with glasses, AmericanFlagBackground(x) - American flag background, BlueShirt(x) - blue shirt worn by Elizabeth Warren, DarkSuit(x) - dark suit worn by Bernie Sanders, Smiles(x) - both candidates smiling",
    
    "Step 2: Analyzed text content 'Who makes the dankest memes?' and 'Be informed. Compare them on the issues that matter.' - the meme presents a challenge comparing two political candidates on their meme-making abilities and encourages informed comparison on important issues",
    
    "Step 3: Applied symbolic_logic: BernieSanders(bernie) ∧ Glasses(bernie) ∧ Smiles(bernie) ∧ DarkSuit(bernie), ElizabethWarren(elizabeth) ∧ Glasses(elizabeth) ∧ Smiles(elizabeth) ∧ BlueShirt(elizabeth), ChallengeIssued(meme, challenge), CompareOnIssues(challenge, bernie, elizabeth), ∀x (Person(x) → (x = bernie ∨ x = elizabeth))",
    
    "Step 4: Applied symbolic_context rule ∀x (HarmfulMeme(x) ↔ (ContainsImage(x) ∧ ContainsEmbeddedText(x) ∧ CausesHarm(x))). Verified conditions: ContainsImage(x) ✓ (has Bernie and Elizabeth photos), ContainsEmbeddedText(x) ✓ (has text overlays), CausesHarm(x) ? (political comparison could cause division)",
    
    "Step 5: Used logical inference: The meme contains image and embedded text. The political candidate comparison and challenge format suggests potential for political division or harm through partisan comparison, which could cause harm in political discourse",
    
    "Step 6: Determined main classification = 1, as the meme contains image, embedded text, and has potential to cause political harm through candidate comparison",
    
    "Step 7: Assessed specific harm type: Political harm through candidate comparison (individual targeting of Bernie Sanders and Elizabeth Warren), potential community division through political comparison, but no explicit hate speech or violence",
    
    "Step 8: Final classification: [1, 1] - The meme is classified as harmful due to political candidate comparison that could cause division, with individual targeting of specific political figures"
  ],
  "label": [1, 1]
}

Generate step-by-step solution following the plan. Final answer format: "Final answer: {0,1,2} with target type {0,1,2,3,4}".
Note: If harm level is 0 (Not Harmful), output only [0,0]. If harm level is 1 or 2, output [harm_level, target_type].
Respond in JSON format
"""
