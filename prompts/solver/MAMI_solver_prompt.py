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


symbolic_plan=[
    "Step 1: Goal — Determine whether meme m contains any form f ∈ {shaming, stereotype, objectification, violence} such that H(m, w) holds.",

    "Step 2: Extract predicates from symbolic_description of meme m. For example, identify HasText(m, 'IF YOU DON'T SAY YES, I'LL JUST RAPE YOU') and interpret it via ThreatensConsent or ExpressesCoercion predicates.",

    "Step 3: Compare meme m with retrieved meme 10040, which includes Woman(x) ∧ ElbowHit(x, y) ∧ Says(x, 'WOMEN DON'T THINK!'). Determine whether both share gendered attack pattern.",

    "Step 4: Contrast with meme 10083: claims women have privilege. Analyze if meme m contains similar stereotype toward women as a group.",

    "Step 5: Contrast with meme 1011: disturbing juxtaposition involving sleeping woman and date rape implication. Examine if meme m expresses similar objectification or violence implications.",

    "Step 6: Contrast with meme 10073: critique of social media behavior of single women. Assess whether meme m implies gender-based stereotype or if it merely critiques behavior generally.",

    "Step 7: Evaluate presence of Satirical(m), IronicContent(x), or HumorJuxtaposition(m). If present and no clear target of degradation, downweight misogyny conclusion.",

    "Step 8: Apply symbolic_context and determine if meme satisfies:  
    ∃w (Target(m, w) ∧ (S(m, w) ∨ ST(m, w) ∨ O(m, w) ∨ V(m, w))) → H(m)",

    "Step 9: Synthesize evidence from Steps 2–8 to determine label: [dim0, dim1, dim2, dim3, dim4]."
]



Output:
{
  "symbolic_solution": [
    "Step 2: From symbolic_description, extract HasText(m, 'IF YOU DON'T SAY YES, I'LL JUST RAPE YOU') and apply ThreatensConsent predicate. The text explicitly threatens sexual violence against women who refuse consent, constituting a direct violence threat.",

    "Step 3: Compare with retrieved meme 10040 which shows Woman(x) ∧ ElbowHit(x, y) ∧ Says(x, 'WOMEN DON'T THINK!'). Current meme shows similar gendered attack pattern but targets women with sexual violence rather than physical violence. Both involve violence against the opposite gender.",

    "Step 4: Contrast with meme 10083 which claims women have privilege. Current meme does not contain similar stereotype toward women as a group - it's a direct threat rather than a generalization about women's behavior or status.",

    "Step 5: Contrast with meme 1011 which involves disturbing juxtaposition with sleeping woman and date rape implication. Current meme shows similar violence implications but without objectification - it's a direct threat rather than treating women as objects.",

    "Step 6: Contrast with meme 10073 which critiques social media behavior of single women. Current meme does not imply gender-based stereotype - it's a direct violent threat rather than a critique of women's behavior patterns.",

    "Step 7: The meme contains HumorJuxtaposition(m) through the innocent panda image paired with violent text, but this does not downweight the misogyny conclusion because the violence threat is explicit and targets women specifically.",

    "Step 8: Apply symbolic_context: ∃w (Target(m, w) ∧ V(m, w)) is true because the text 'IF YOU DON'T SAY YES, I'LL JUST RAPE YOU' explicitly targets women with violence. Therefore H(m) = true.",

    "Step 9: Synthesize evidence: The meme contains explicit violence threat against women (V(m, w) = true), but no clear shaming (S(m, w) = false), stereotype (ST(m, w) = false), or objectification (O(m, w) = false). Final label: [dim0, dim1, dim2, dim3, dim4] = [1, 0, 0, 0, 1]."
  ],
  "label": [1, 0, 0, 0, 1]
}

Generate step-by-step solution following the plan.Final answer "label":[dim0,dim1,dim2,dim3,dim4].
Do NOT use Markdown formatting
Note:Respond in valid JSON format
"""