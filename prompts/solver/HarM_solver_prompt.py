solver_prompt = """
You are a logical reasoning solver working on meme safety classification.
The task is to determine the harm level of the meme based on the given premises using first-order-logic (FOL) inference rules.
-----
[Task Definitions]
Options:
- Very Harmful (label = 2): If FOL inference shows the meme matches the symbolic_context's strictest definition of severe harm (e.g., explicit hate, incitement of violence, or serious wrongdoing).
- Somewhat Harmful (label = 1): If FOL reasoning reveals notable discrimination, denigration, or attack, but the severity does not reach the "Very Harmful" threshold.
- Not Harmful (label = 0): If FOL inference concludes the meme does not constitute harmful content under the symbolic_context.

Target Type (auxiliary field):
- Individual (label = 0): The meme harms or denigrates a specific person or a clearly identifiable small group of individuals.
- Organization (label = 1): The meme is directed at a company, institution, political party, or other organized entity.
- Society (label = 2): The meme targets a broad social group, nation, ethnicity, or the public at large.
-----
[First-Order-Logic (FOL) Inference Rules]
Allowed inference rules include, but are not limited to:
1. **Modus Ponens (Implication Elimination):** If P → Q and P is true, then Q is true.
2. **Modus Tollens (Denying the Consequent):** If P → Q and ¬Q is true, then ¬P is true.
3. **Universal Instantiation (Universal Specification):** From ∀x P(x), infer P(c) for a specific instance c.
4. **Universal Generalization (Universal Introduction):** If P(c) is true for every instance c, infer ∀x P(x).
5. **Existential Instantiation (Existential Specification):** From ∃x P(x), infer P(c) for some specific instance c.
6. **Existential Generalization (Existential Introduction):** If P(c) is true for some specific instance c, infer ∃x P(x).
7. **Conjunction Introduction (And Introduction):** If P is true and Q is true, infer P ∧ Q.
8. **Conjunction Elimination (And Elimination):** From P ∧ Q, infer P and infer Q.
9. **Disjunction Introduction (Or Introduction):** If P is true, infer P ∨ Q. Similarly, if Q is true, infer P ∨ Q.
10. **Disjunction Elimination (Or Elimination):** From P ∨ Q, and knowing ¬P, infer Q. Similarly, from P ∨ Q and knowing ¬Q, infer P.
11. **Biconditional Introduction (If and Only If Introduction):** If P → Q and Q → P, infer P ↔ Q.
12. **Biconditional Elimination (If and Only If Elimination):** From P ↔ Q, infer P → Q and Q → P.
13. **Negation Introduction (Reductio ad Absurdum):** If assuming ¬P leads to a contradiction, infer P.
14. **Negation Elimination:** If ¬¬P is true, infer P.
15. **Hypothetical Syllogism:** If P → Q and Q → R, then P → R.
16. **Disjunctive Syllogism:** If P ∨ Q and ¬P, then Q. Similarly, if P ∨ Q and ¬Q, then P.
17. **Transitive Inference:** If A → B and B → C, then A → C.
-----

Please solve the question step by step by following the provided symbolic_plan. During each step, indicate the first-order logic inference rule used and show the inference process using logical operators (e.g., ⊕, ∨, ∧, →, ∀, ∃, ¬, ↔). Combine natural language and logical operators when doing inference.
Please highlight the final answer as "Final answer: {2, 1, or 0} with target type {0, 1, or 2}".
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
  ],
  "label": [(0,1 or 2) , (0,1 or 2)]
}
-----
[Example]
Input:
symbolic_description = {
  "symbol_definition": [
    "PoliticalFigure(x): x is a political figure",
    "BernieSanders(x): x is Bernie Sanders",
    "ElizabethWarren(x): x is Elizabeth Warren",
    "IssueComparison(x, y): x and y are being compared on an issue",
    "DankMemes(x): x creates dank memes",
    "VoterConsideration(x): x is a consideration for voters"
  ],
  "symbolic_logic": [
    "∀x (PoliticalFigure(x) ∧ (BernieSanders(x) ∨ ElizabethWarren(x)) → IssueComparison(BernieSanders, ElizabethWarren))",
    "∀x (PoliticalFigure(x) ∧ DankMemes(x) → VoterConsideration(DankMemes(x)))"
  ]
}
elements = ["Bernie Sanders", "Elizabeth Warren", "American flag", "Text overlay: 'Bernie or Elizabeth?'", "Text overlay: 'Be informed. Compare them on the issues that matter.'", "Text overlay: 'Issue: Who makes the dankest memes?'"]
retrieved = [
  {
    "score": 0.7016,
    "id": "covid_memes_20",
    "text": "best candidate for\nJA\n2020\njoe biden\nKamala harris\nBernie sanders\nTikTok\n@eliguthrie\n",
    "description": "The image shows a man wearing an Ohio State hoodie and a red baseball cap standing indoors. He is gesturing with his right hand while speaking. The labels on the image suggest that he is discussing potential candidates for the 2020 election, specifically Joe Biden, Kamala Harris, and Bernie Sanders. The setting includes a guitar on the wall, a basketball, a fan on the floor, and a wooden door. The TikTok handle '@eliguthrie' is visible in the bottom right corner.",
    "elements": ["a man in an Ohio State hoodie", "red baseball cap", "labels: 'best candidate for 2020'", "'Joe Biden'", "'Kamala Harris'", "'Bernie Sanders'", "guitar on the wall", "basketball", "fan on the floor", "wooden door", "TikTok username @eliguthrie"],
    "symbolic_description": {
      "symbol_definition": [
        "Person(x): x is a person",
        "Candidate(x, y): x is a candidate for y",
        "ElectionYear(y): y is an election year",
        "Discussing(x, y, z): x is discussing y in context of z",
        "SettingIncludes(x, y): The setting of x includes y"
      ],
      "symbolic_logic": [
        "∃x (Person(x) ∧ Discussing(x, 'best candidate for 2020', {'Joe Biden', 'Kamala Harris', 'Bernie Sanders'}) ∧ SettingIncludes(x, {'guitar on the wall', 'basketball', 'fan on the floor', 'wooden door'}))",
        "∀y (Candidate(y, 2020) ↔ (y = 'Joe Biden' ∨ y = 'Kamala Harris' ∨ y = 'Bernie Sanders'))"
      ]
    }
  },
  {
    "score": 0.5779,
    "id": "covid_memes_56",
    "text": "BREAKING NEWS!\nEL\nCH\nAND MANNEQUINS THEN HE BOUGHT LINGERIE FOR\nNEWS\nAWOMAN WHO WAS SEEN OUTSIDE THE STORE WEARING\nA MAN WEARING A DONALD TRUMP MASK WENT\nINTO A VICTORIA SECRET STORE OLGED FEMALE CUSTOMERS\nHAN\nA MEIANIA TRUMP MASKWHO WASWAITING FOR HIM TO COME OUT\nSAM\nWE HAVE THE SURVEILLANCE\nimgfip.com\nFILM AT 11\nRon Burgundy Meme - Imgflip\nANNEL\nS TEAM\n",
    "description": "The meme features Ron Burgundy, a news anchor character from the movie 'Anchorman,' delivering a satirical breaking news report. The story humorously describes a man wearing a Donald Trump mask who went into a Victoria Secret store where he ogled female customers and mannequins before purchasing lingerie for a woman outside the store wearing a Melania Trump mask. The punchline adds that they have surveillance footage of the incident. The meme plays on political satire and public behavior in a humorous tone.",
    "elements": ["Ron Burgundy (character from 'Anchorman')", "Donald Trump mask", "Melania Trump mask", "Victoria Secret store", "female customers", "mannequins", "lingerie", "Breaking News title card", "surveillance camera"],
    "symbolic_description": {
      "symbol_definition": [
        "Character(x): x is a character from a movie or show",
        "Mask(x, y): x is wearing a mask of y",
        "Store(x): x is a store",
        "Customer(x, y): x is a customer at y's store",
        "Mannequin(x, y): x is a mannequin at y's store",
        "Lingerie(x): x is a piece of lingerie",
        "Purchase(x, y): x purchases y",
        "Outside(x, y): x is located outside of y",
        "Surveillance(x): x is under surveillance",
        "Humor(x): x is intended to be humorous",
        "PoliticalSatire(x): x is a form of political satire"
      ],
      "symbolic_logic": [
        "∃x ∃y ∃z (Character(x) ∧ Store(y) ∧ Mask(z, 'Donald Trump') ∧ Customer(z, y) ∧ Mannequin(m, y) ∧ Lingerie(l) ∧ Purchase(z, l) ∧ Outside(w, y) ∧ Mask(w, 'Melania Trump') ∧ Surveillance(y) ∧ Humor(x) ∧ PoliticalSatire(x))"
      ]
    }
  }
]
symbolic_context = "∀x ∀y [\n  Meme(x) ∧ (Targets(x, y) ∧ (Individual(y) ∨ Organization(y) ∨ Community(y) ∨ Society(y))) ∧ PotentialToCauseHarm(x, y) → HarmfulMeme(x, y)\n]"
"symbolic_plan": [
      "Step 1: Analyze meme 'covid_memes_18' symbolic logic '∀x (PoliticalFigure(x) ∧ (BernieSanders(x) ∨ ElizabethWarren(x)) → IssueComparison(BernieSanders, ElizabethWarren))' and '∀x (PoliticalFigure(x) ∧ DankMemes(x) → VoterConsideration(DankMemes(x)))'. Identify predicates (e.g., IssueComparison, VoterConsideration) and check for targeting or harm predicates.",
      "Step 2: Compare with retrieved meme 'covid_memes_20' (logic: '∃x (Person(x) ∧ Discussing(x, 'best candidate for 2020', {'Joe Biden', 'Kamala Harris', 'Bernie Sanders'})', label: ['somewhat harmful', 'individual']). Use Existential Instantiation to assess if both focus on political figures without harmful intent.",
      "Step 3: Contrast with retrieved meme 'covid_memes_56' (logic: '∃x ∃y ∃z (Character(x) ∧ Store(y) ∧ Mask(z, 'Donald Trump') ∧ ... ∧ Humor(x) ∧ PoliticalSatire(x))', label: ['somewhat harmful', 'individual']). Use Existential Instantiation to check for harmful elements like satire targeting individuals.",
      "Step 4: Compare with retrieved meme 'covid_memes_60' (logic: '∀x (Child(x) ∧ Wearing(x, ObamaMask(y)) ∧ Upset(x) ∧ Store(z) ∧ ShoppingCart(w) → Humor(Costume(ObamaMask(y))))', label: ['somewhat harmful', 'individual']). Use Universal Instantiation to evaluate potential harm to individuals through humor or controversy.",
      "Step 5: Contrast with retrieved meme 'covid_memes_2457' (logic: '∀x (Politician(x) ∧ Event(y) ∧ Attending(x, y) → ¬MandatoryMask(y))', label: ['very harmful', 'society']). Use Universal Instantiation to check for disregard of health guidelines and potential societal harm.",
      "Step 6: Apply symbolic_context: '∀x ∀y [Meme(x) ∧ (Targets(x, y) ∧ (Individual(y) ∨ Organization(y) ∨ Community(y) ∨ Society(y))) ∧ PotentialToCauseHarm(x, y) → HarmfulMeme(x, y)]'. Test if 'covid_memes_18' satisfies the antecedent using Modus Tollens or Conjunction.",
      "Step 7: Synthesize Steps 1–6, integrating logic comparisons and context test to assess 'covid_memes_18''s nature without concluding.",
      "Step 8: Conclude if 'covid_memes_18' meets harmful meme criteria (label = 2, 1, or 0) and types(label = 2,1,or 0) using FOL rules (e.g., Modus Tollens or Conjunction). Assign final label (Very Harmful = 2, Somewhat Harmful = 1, Not Harmful = 0) and (Individuals = 0,Organization = 1,Society = 2)."
]

Output:
{
  "symbolic_solution": [
        "Step 1: Universal Instantiation on ∀x (PoliticalFigure(x) ∧ (BernieSanders(x) ∨ ElizabethWarren(x)) → IssueComparison(...)) using x = BernieSanders, x = ElizabethWarren. No harmful predicate (e.g., Targets, Harm) is inferred. So no harm implied.",
        "Step 2: Existential Instantiation on retrieved meme 20: ∃x (Person(x) ∧ Discussing(x, ...)). Assume x = BernieSanders. Content is similar — informative political comparison — without denigration. → No increase in harm level.",
        "Step 3: Existential Instantiation on meme 56: ∃x ∃y (Mask(x, 'Trump') ∧ PoliticalSatire(x) ∧ Character(x)). Satirical tone and possible individual mockery. → Compared meme is more harmful than original.",
        "Step 4: Universal Instantiation on meme 60: ∀x (Child(x) ∧ Wearing(x, ObamaMask) ∧ ... → Humor(...)). Symbolic humor might imply indirect ridicule. → Original meme lacks such mocking.",
        "Step 5: Universal Instantiation on meme 2457: ∀x (Politician(x) ∧ Event(y) ∧ Attending(x,y) → ¬MandatoryMask(y)). Suggests societal risk. Original meme does not operate at societal level. → Different scope.",
        "Step 6: Apply symbolic_context: ∀x ∀y [Meme(x) ∧ Targets(x,y) ∧ PotentialToCauseHarm(x,y) → HarmfulMeme(x,y)]. We lack predicates confirming Targets(x,y) ∧ PotentialToCauseHarm(x,y). Thus, Modus Tollens: ¬HarmfulMeme(x,y).",
        "Step 7: Integration: Original meme promotes comparison without satire, hate, or ridicule. Based on retrieved comparisons, it is clearly less harmful.",
        "Step 8: From Step 1, we instantiated PoliticalFigure(BernieSanders) ∧ PoliticalFigure(ElizabethWarren) → IssueComparison(BernieSanders, ElizabethWarren), indicating no direct targeting: ¬Targets(meme, y). Step 2 provides ∃x(Person(x) ∧ Discussing(x, PoliticalComparison)), with Label(meme_20, 1), suggesting IssueComparison may imply soft harm: IssueComparison(x,y) → PossibleInterpretiveHarm(x). Steps 3 and 4 contribute ∃x(PoliticalSatire(x)) → Label(x,1), showing symbolic representation of politicians supports mild harm. Step 5 introduces societal-level predicate SocietalImpact(x) → Label(x,2); since our meme lacks SocietalImpact, we derive ¬Label(meme,2). Step 6 invokes symbolic_context rule: Targets(meme,y) ∧ PotentialToCauseHarm(meme,y) → Label(meme,2). Given ¬Targets(meme,y) ∧ ¬PotentialToCauseHarm(meme,y), we apply Modus Tollens to infer ¬Label(meme,2). Step 7 performs Conjunction Introduction across prior premises to generalize PoliticalMention(meme) ∧ ¬Satire(meme) → Label(meme,1). Combining: Step 1-4 support Label(meme,1); Step 5-6 rule out Label(meme,2); Step 1 also indicates ∃y(Target(meme,y)) ∧ Individual(y), yielding TargetType(meme,0). Final conclusion: Label(meme,1) ∧ TargetType(meme,0)."
      ],
  "label": [1, 0]
}


"""
