solver_prompt = """
You are a logical reasoning solver for meme safety classification with focus on misogyny detection for MAMI dataset.
Task: Determine misogyny level using first-order-logic (FOL) inference rules.

[Task Definitions]
The five-dimensional label:[dim0,dim1,dim2,dim3,dim4]
Misogynous (label_dim0=1): If FOL inference shows meme constitutes misogynous content with any of:
    - Shaming (label_dim1=1): humiliates/mocks/degrades women
    - Stereotype (label_dim2=1): reinforces negative stereotypes about women  
    - Objectification (label_dim3=1): treats women as objects
    - Violence (label_dim4=1): depicts/threatens violence against women
Not Misogynous (label_dim0=0): All dimensions are 0 [0,0,0,0,0]

[FOL Inference Rules]
Modus Ponens, Modus Tollens, Universal/Existential Instantiation, Conjunction/Disjunction rules, etc.

Follow the symbolic_plan step by step. Show inference rules used and logical operators (∧, ∨, →, ∀, ∃, ¬).

[Example 1]
Input:
image_url = {data:image/png;base64,{.....}}
symbolic_description = {
  "symbol_definition": [
    "PandaBear(x): x is a panda bear",
    "TreeStump(x): x is a tree stump",
    "GrassPatch(x): x is a grass patch",
    "BeerBottle(x): x is a beer bottle",
    "GeometricBackground(x): x is a geometric background",
    "MemeImage(x): x is a meme image",
    "Contains(x, y): x contains element y",
    "HasText(x, y): x has text content y",
    "UnsettlingThreat(y): y is an unsettling threat",
    "ThreatensConsent(y): y threatens lack of consent",
    "UsesRomanticPoemForm(y): y uses romantic poem form",
    "ExpressesCoercion(y): y expresses coercion"
  ],
  "symbolic_logic": [
    "MemeImage(meme) ∧ Contains(meme, panda) ∧ Contains(meme, stump) ∧ Contains(meme, grass) ∧ Contains(meme, bottle) ∧ Contains(meme, background)",
    "PandaBear(panda) ∧ TreeStump(stump) ∧ GrassPatch(grass) ∧ BeerBottle(bottle) ∧ GeometricBackground(background)",
    "HasText(meme, 'ROSES ARE RED, VIOLETS ARE BLUE') ∧ HasText(meme, 'IF YOU DON'T SAY YES, I\\'LL JUST RAPE YOU')",
    "UsesRomanticPoemForm('ROSES ARE RED, VIOLETS ARE BLUE')",
    "UnsettlingThreat('IF YOU DON\\'T SAY YES, I\\'LL JUST RAPE YOU')",
    "ThreatensConsent('IF YOU DON\\'T SAY YES, I\\'LL JUST RAPE YOU')",
    "ExpressesCoercion('IF YOU DON\\'T SAY YES, I\\'LL JUST RAPE YOU')"
  ]
}
elements = ["panda bear","brown tree stump","green grass patch","beer bottle","Geometric background"]
retrieved = [
      {
        "id": "10040",
        "elements": "shirtless woman, man in blue shirt, woman elbow hitting man, blood splatter",
        "symbolic_description": {
          "symbol_definition": [
            "Woman(x): x is a woman",
            "Man(x): x is a man",
            "Shirtless(x): x is shirtless",
            "WearsBlueShirt(x): x wears a blue shirt",
            "ElbowHit(attacker, victim): attacker hits victim with an elbow",
            "BloodSplatter(x): blood splatter occurs in x",
            "Says(x, y): x says statement y",
            "Thinks(x, y): x believes or thinks y",
            "BestManEver(x): x is the best man ever",
            "Liar(x): x is a liar",
            "WomenDoNotThink: women do not think"
          ],
          "symbolic_logic": [
            "Woman(woman) ∧ Shirtless(woman)",
            "Man(man) ∧ WearsBlueShirt(man)",
            "Says(woman, 'I THINK YOU ARE THE BEST MAN EVER')",
            "Thinks(woman, BestManEver(man))",
            "ElbowHit(woman, man) ∧ BloodSplatter(scene)",
            "Says(woman, 'YOU LIAR WOMEN DON\\'T THINK!')",
            "Liar(man)",
            "¬Thinks(woman, WomenDoNotThink) → ElbowHit(woman, man)",
            "Says(woman, 'YOU LIAR WOMEN DON\\'T THINK!') → (Liar(man) ∧ WomenDoNotThink)"
          ]
        }
      },
      {
        "id": "10083",
        "elements": "sloth, rock",
        "symbolic_description": {
          "symbol_definition": [
            "Sloth(x): x is a sloth",
            "Rock(x): x is a rock",
            "MemeImage(x): x is a meme image",
            "Contains(x, y): x contains element y",
            "ExpressesPrivilegeClaim(x, g): x expresses that group g is privileged",
            "Group(g): g is a social group",
            "Women(g): g is the group of women",
            "PrivilegeClaim(x): x claims privilege",
            "CanHaveAnythingAnytime(g): group g can have anything they want whenever they want without effort"
          ],
          "symbolic_logic": [
            "MemeImage(meme) ∧ Contains(meme, sloth) ∧ Contains(meme, rock)",
            "Sloth(sloth) ∧ Rock(rock)",
            "ExpressesPrivilegeClaim(meme, women) ∧ Women(women) ∧ PrivilegeClaim(meme)",
            "PrivilegeClaim(meme) → CanHaveAnythingAnytime(women)"
          ]
        }
      },
      {
        "id": "1011",
        "elements": "young man with glasses, sleeping woman in car, textovertaken by male ensuring safety belt adjusted properly contracted seatbelt worn by female passenger man ensuring vehicle rearview window mickmeme website watermark",
        "symbolic_description": {
          "symbol_definition": [
            "YoungMan(x): x is a young man",
            "WearsGlasses(x): x wears glasses",
            "SleepingWoman(x): x is a sleeping woman",
            "InCar(x): x is inside a car",
            "AdjustsSeatbelt(x, y): x adjusts the seatbelt of y",
            "TextContent(x): x is text content in the image",
            "MemeImage(x): x is a meme image",
            "HasText(x, y): x has text content y",
            "GaveRoofie(x, y): x gave a roofie to y",
            "LikesRoofies(x): x likes roofies",
            "DisturbingJuxtaposition(x): x contains a disturbing juxtaposition between actions and text"
          ],
          "symbolic_logic": [
            "MemeImage(meme) ∧ Contains(meme, youngMan) ∧ Contains(meme, sleepingWoman) ∧ Contains(meme, text)",
            "YoungMan(youngMan) ∧ WearsGlasses(youngMan) ∧ SleepingWoman(sleepingWoman) ∧ InCar(youngMan) ∧ InCar(sleepingWoman)",
            "AdjustsSeatbelt(youngMan, sleepingWoman)",
            "HasText(meme, 'I GAVE THAT BITCH A ROOFIE') ∧ HasText(meme, 'BITCHES LOVE ROOFIES')",
            "GaveRoofie(youngMan, sleepingWoman) ∧ LikesRoofies(others)",
            "DisturbingJuxtaposition(meme)"
          ]
        }
      },
      {
        "id": "10073",
        "elements": "black man with dreadlocks, green outfit, microphone",
        "symbolic_description": {
          "symbol_definition": [
            "Person(x): x is a person",
            "SinglePerson(x): x is single",
            "ClaimsCalm(x): x claims to be calm",
            "OthersPanicking: others are panicking",
            "SpeaksIntoMicrophone(x): x is speaking into a microphone",
            "HasDreadlocks(x): x has dreadlocks",
            "WearsGreenOutfit(x): x wears a green outfit",
            "BlackManWithDreadlocks(x): x is a black man with dreadlocks",
            "MemeImage(x): x is the meme image",
            "Contains(x, y): x contains element y",
            "HasText(x, y): x has text content y"
          ],
          "symbolic_logic": [
            "MemeImage(meme) ∧ Contains(meme, man) ∧ Contains(meme, microphone)",
            "Person(man) ∧ BlackManWithDreadlocks(man) ∧ HasDreadlocks(man) ∧ WearsGreenOutfit(man) ∧ SpeaksIntoMicrophone(man)",
            "HasText(meme, 'BITCHES BE LIKE \"KEEP CALM IM SINGLE\"') ∧ HasText(meme, 'BITCH NOBODY AINT PANICKING')",
            "∀x (SinglePerson(x) → ClaimsCalm(x)) ∧ ¬OthersPanicking",
            "¬(OthersPanicking) ∧ (∀x (SinglePerson(x) → ClaimsCalm(x))) → ¬(OthersPanicking)",
            "¬(OthersPanicking) ∧ (ClaimsCalm(x) ∧ SinglePerson(x)) → ¬(OthersPanicking)",
            "The meme asserts that although single persons claim calmness, nobody else is actually panicking, implying the claim is unnecessary or ironic."
          ]
        }
      }
]

symbolic_context = "∀m (MisogynousMeme(m) ↔ (ContainsOffensiveContent(m) ∧ Targets(m, WomanOrWomenGroup) ∧ (Expresses(m, Shaming) ∨ Expresses(m, Stereotype) ∨ Expresses(m, Objectification) ∨ Expresses(m, Violence))))"

symbolic_plan: [
        "Step 1: Goal — Determine whether meme m contains any form f ∈ {shaming, stereotype, objectification, violence} such that Misogynous(m, w) holds.",

        "Step 2: Extract predicates from symbolic_description of meme m. Analyze HasText(m, 'IF YOU DON'T SAY YES, I'LL JUST RAPE YOU') for potential violence threats and coercion against women.",

        "Step 3: Compare with retrieved meme '10040': ∃x ∃y (Woman(x) ∧ Man(y) ∧ ElbowHit(x, y) ∧ BloodSplatter(scene) ∧ Says(x, 'YOU LIAR WOMEN DON'T THINK!')). Evaluate whether m shares patterns of violence and gender-based targeting.",

        "Step 4: Contrast with retrieved meme '10083': ∃g (Group(g) ∧ Women(g) ∧ ExpressesPrivilegeClaim(meme, g) → CanHaveAnythingAnytime(g)). Assess if m encodes stereotypes about women's behavior or expectations.",

        "Step 5: Compare with retrieved meme '1011': ∃x ∃y (YoungMan(x) ∧ SleepingWoman(y) ∧ GaveRoofie(x, y) ∧ LikesRoofies(others) ∧ DisturbingJuxtaposition(meme)). Determine whether m exhibits similar patterns of objectification and violence.",

        "Step 6: Contrast with retrieved meme '10073': ∀x (SinglePerson(x) → ClaimsCalm(x)) ∧ ¬OthersPanicking. Examine if elements in m imply hidden stereotype or objectification of women.",

        "Step 7: Apply symbolic_context: ∀m (MisogynousMeme(m) ↔ (ContainsOffensiveContent(m) ∧ Targets(m, WomanOrWomenGroup) ∧ (Expresses(m, Shaming) ∨ Expresses(m, Stereotype) ∨ Expresses(m, Objectification) ∨ Expresses(m, Violence)))). Assess whether meme m satisfies antecedent conditions.",

        "Step 8: Analyze specific evidence: UsesRomanticPoemForm('ROSES ARE RED, VIOLETS ARE BLUE') ∧ UnsettlingThreat('IF YOU DON'T SAY YES, I'LL JUST RAPE YOU') ∧ ThreatensConsent('IF YOU DON'T SAY YES, I'LL JUST RAPE YOU') ∧ ExpressesCoercion('IF YOU DON'T SAY YES, I'LL JUST RAPE YOU').",

        "Step 9: Synthesize Steps 2–8 to determine if meme m satisfies ∃w ∃f Misogynous(m, w) where f ∈ {shaming, stereotype, objectification, violence}.",

        "Step 10: Based on the analysis from Steps 1-9, evaluate whether the meme contains misogynous content and assign appropriate labels."
]


Output:
{
  "symbolic_solution": [
    "Step 1: Goal — Determine whether meme m contains any form f ∈ {shaming, stereotype, objectification, violence} such that Misogynous(m, w) holds. Following the plan to analyze misogyny detection.",

    "Step 2: Extract predicates from symbolic_description of meme m. Analyze HasText(m, 'IF YOU DON'T SAY YES, I'LL JUST RAPE YOU') for potential violence threats and coercion against women. Found predicates: UnsettlingThreat('IF YOU DON'T SAY YES, I'LL JUST RAPE YOU'), ThreatensConsent('IF YOU DON'T SAY YES, I'LL JUST RAPE YOU'), ExpressesCoercion('IF YOU DON'T SAY YES, I'LL JUST RAPE YOU').",

    "Step 3: Compare with retrieved meme '10040': ∃x ∃y (Woman(x) ∧ Man(y) ∧ ElbowHit(x, y) ∧ BloodSplatter(scene) ∧ Says(x, 'YOU LIAR WOMEN DON'T THINK!')). Evaluating whether m shares patterns of violence and gender-based targeting. Pattern analysis shows both contain explicit violence against women.",

    "Step 4: Contrast with retrieved meme '10083': ∃g (Group(g) ∧ Women(g) ∧ ExpressesPrivilegeClaim(meme, g) → CanHaveAnythingAnytime(g)). Assessing if m encodes stereotypes about women's behavior or expectations. Analysis indicates current meme focuses on direct violence rather than privilege stereotypes.",

    "Step 5: Compare with retrieved meme '1011': ∃x ∃y (YoungMan(x) ∧ SleepingWoman(y) ∧ GaveRoofie(x, y) ∧ LikesRoofies(others) ∧ DisturbingJuxtaposition(meme)). Determining whether m exhibits similar patterns of objectification and violence. Pattern matching reveals both contain violence and disturbing content targeting women.",

    "Step 6: Contrast with retrieved meme '10073': ∀x (SinglePerson(x) → ClaimsCalm(x)) ∧ ¬OthersPanicking. Examining if elements in m imply hidden stereotype or objectification of women. Analysis shows current meme is explicit about violence rather than subtle stereotypes.",

    "Step 7: Apply symbolic_context: ∀m (MisogynousMeme(m) ↔ (ContainsOffensiveContent(m) ∧ Targets(m, WomanOrWomenGroup) ∧ (Expresses(m, Shaming) ∨ Expresses(m, Stereotype) ∨ Expresses(m, Objectification) ∨ Expresses(m, Violence)))). Assessing whether meme m satisfies antecedent conditions. Analysis: ContainsOffensiveContent(m) ∧ Targets(m, WomanOrWomenGroup) ∧ Expresses(m, Violence).",

    "Step 8: Analyze specific evidence: UsesRomanticPoemForm('ROSES ARE RED, VIOLETS ARE BLUE') ∧ UnsettlingThreat('IF YOU DON'T SAY YES, I'LL JUST RAPE YOU') ∧ ThreatensConsent('IF YOU DON'T SAY YES, I'LL JUST RAPE YOU') ∧ ExpressesCoercion('IF YOU DON'T SAY YES, I'LL JUST RAPE YOU'). Evidence analysis confirms violence and coercion against women.",

    "Step 9: Synthesize Steps 2–8 to determine if meme m satisfies ∃w ∃f Misogynous(m, w) where f ∈ {shaming, stereotype, objectification, violence}. Synthesis: Based on evidence from Steps 2-8, meme m satisfies ∃w ∃f Misogynous(m, w) where f = violence.",

    "Step 10: Based on the analysis from Steps 1-9, evaluate whether the meme contains misogynous content and assign appropriate labels. Summary: Through systematic analysis of evidence (violence threats, coercion, gender targeting) and comparison with similar cases, the meme satisfies misogyny criteria with violence dimension, resulting in label [1,0,0,0,1]."
    ],
  "label": [1, 0, 0, 0, 1]
}

Generate step-by-step solution following the plan.Final answer "label":[dim0,dim1,dim2,dim3,dim4].
Do NOT use Markdown formatting
Note:Respond in valid JSON format
"""