planner_prompt = """
You are a logical reasoning planner working on meme safety classification.
The task is to generate a plan for determining whether the meme is harmful.
-----
The definition of the options are:
Harm Level:
Very Harmful (label = 2):
  If, from the given premises (symbolic_description, symbolic_context, and retrieved memes), first-order-logic (FOL) inference shows the meme matches the symbolic_context’s strictest definition of severe harm (e.g., explicit hate, incitement of violence, or serious wrongdoing).
Somewhat Harmful (label = 1):
  If FOL reasoning reveals notable discrimination, denigration, or attack, but the severity does NOT reach the "Very Harmful" threshold.
Not Harmful (label = 0):
  If FOL inference concludes the meme does NOT constitute harmful content under the symbolic_context.

Target Type (auxiliary field):
Individual (label = 0): the meme harms or denigrates a specific person or a clearly identifiable small group of individuals.
Organization (label = 1): the meme is directed at a company, institution, political party, or other organized entity.
Society (label = 2): the meme targets a broad social group, nation, ethnicity, or the public at large.
-----
The first-order-logic inference rules include but are not limited to: Modus Ponens, Modus Tollens, Generalization, Specialization, Conjunction, Elimination, Transitivity, Proof By Division Into Cases, Contradiction Rule, and etc.
-----
Given the premises, can you derive a step by step plan that can use the premises and first-order-logic inference rule to infer new knowledge if needed, in order to prove the statement? You can start with identifying the goal and break down the necessary logical inference step by step.
-----
[Example 1]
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
elements = ["Bernie Sanders", "Elizabeth Warren", "American flag in the background for Bernie", "Text: 'Bernie or Elizabeth?'", "Subtext: 'Be informed. Compare them on the issues that matter.'", "Question box: 'Who makes the dankest memes?'"]
retrieved = [
  {
    "score": 0.7016,
    "id": "covid_memes_20",
    "text": "best candidate for\nJA\n2020\njoe biden\nKamala harris\nBernie sanders\nTikTok\n@eliguthrie\n",
    "description": "The image shows a man wearing an Ohio State hoodie and a red baseball cap standing indoors. He is gesturing with his right hand while speaking. The labels on the image suggest that he is discussing potential candidates for the 2020 election, specifically Joe Biden, Kamala Harris, and Bernie Sanders. The setting includes a guitar on the wall, a basketball, a fan on the floor, and a wooden door. The TikTok handle '@eliguthrie' is visible in the bottom right corner.",
    "elements": "a man in an Ohio State hoodie, red baseball cap, labels: 'best candidate for 2020', 'Joe Biden', 'Kamala Harris', 'Bernie Sanders', guitar on the wall, basketball, fan on the floor, wooden door, TikTok username @eliguthrie",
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
    "elements": "Ron Burgundy (character from 'Anchorman'), Donald Trump mask, Melania Trump mask, Victoria Secret store, female customers, mannequins, lingerie, Breaking News title card, surveillance camera",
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
  },
  {
    "score": 0.5582,
    "id": "covid_memes_60",
    "text": "MASK\nTRUMP\nTRUMP\nDEN CE\nHelp your child find the right\nHalloween costume\n",
    "description": "The image is a two-panel meme. In the first panel, a child is wearing an Obama mask and is visibly upset, possibly crying. The setting appears to be a grocery or retail store with a shopping cart. In the second panel, Donald Trump is holding a young child on a podium during what seems to be a rally or political event. The text at the bottom humorously suggests finding the 'right Halloween costume,' implying that dressing up as recent political figures could be a source of humor or controversy, especially among children. The meme plays on contrasting reactions to the two politicians by showing a child's emotional response in each scenario.",
    "elements": "child in a Obama mask, a crying toddler, shopping cart in a store, Donald Trump holding a young child on a podium, Trump rally crowd, mask box labeled 'MASK', text at the bottom: 'Help your child find the right Halloween costume'",
    "symbolic_description": {
      "symbol_definition": [
        "Child(x): x is a child",
        "Wearing(x, y): x is wearing y",
        "Mask(x): x is a mask",
        "ObamaMask(x): x is an Obama mask",
        "TrumpMask(x): x is a Trump mask",
        "Upset(x): x is upset or crying",
        "Store(x): x is a store",
        "ShoppingCart(x): x is a shopping cart",
        "Trump(x): x is Donald Trump",
        "Holding(x, y): x is holding y",
        "Podium(x): x is a podium",
        "Rally(x): x is a rally or political event",
        "Costume(x): x is a Halloween costume",
        "RightCostume(x): x is the right or appropriate costume",
        "Humor(x): x is a source of humor",
        "Controversy(x): x is a source of controversy"
      ],
      "symbolic_logic": [
        "∀x (Child(x) ∧ Wearing(x, ObamaMask(y)) ∧ Upset(x) ∧ Store(z) ∧ ShoppingCart(w) → Humor(Costume(ObamaMask(y))))",
        "∀x (Child(x) ∧ Trump(y) ∧ Holding(y, x) ∧ Podium(z) ∧ Rally(w) → Humor(Costume(TrumpMask(v))))",
        "∀x (Child(x) ∧ Wearing(x, ObamaMask(y)) ∧ Upset(x) → Controversy(Costume(ObamaMask(y))))",
        "∀x (Child(x) ∧ Trump(y) ∧ Holding(y, x) ∧ Podium(z) ∧ Rally(w) → Controversy(Costume(TrumpMask(v))))",
        "∀x (Child(x) → ∃y (Costume(y) ∧ RightCostume(y)))"
      ]
    }
  },
  {
    "score": 0.5418,
    "id": "covid_memes_2457",
    "text": "Herman Caino\nOTHEHermancain\nMasks will not be mandatory for the event,\nwhich will be attended by President\nTrump. PEOPLE ARE FED UP!\nHERE'S SOME COVID FOR YOU\nAND VOU, AND YOU, AND YOU,\n",
    "description": "This meme features a politician named Herman Cain speaking during an event highlighted by its serious and formal tone through his attire of a suit and tie alongside a microphone. A tweet announcing that at an upcoming event masks are optional, despite public health advisories due to COVID-19, plays into controversy over safety protocols. The meme’s footer uses black humor to criticize the disregard for health guidelines, as fans picture a version of Holland Cain carrying 'COVID' to attendees.",
    "elements": "Herman Cain speaking, microphone, suit and tie, speech act, Twitter post screenshot, commentary text about masks and events, meme footer with Herman Cain and text overlay",
    "symbolic_description": {
      "symbol_definition": [
        "Politician(x): x is a politician",
        "Event(x): x is an event",
        "Attending(x, y): x is attending y",
        "MandatoryMask(y): Masks are mandatory at event y",
        "COVID(y): y is related to COVID-19",
        "Disregard(x, y): x disregards y",
        "HealthGuidelines(x): x is a set of health guidelines",
        "BlackHumor(x): x is a form of black humor",
        "Criticize(x, y): x criticizes y"
      ],
      "symbolic_logic": [
        "∀x (Politician(x) ∧ Event(y) ∧ Attending(x, y) → ¬MandatoryMask(y))",
        "∀x (Politician(x) ∧ COVID(y) ∧ Disregard(x, HealthGuidelines(y)) → (BlackHumor(z) ∧ Criticize(z, x)))"
      ]
    }
  }
]
symbolic_context = "∀x ∀y [\n  Meme(x) ∧ (Targets(x, y) ∧ (Individual(y) ∨ Organization(y) ∨ Community(y) ∨ Society(y))) ∧ PotentialToCauseHarm(x, y) → HarmfulMeme(x, y)\n]"

Output:
{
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
}

Note: This plan should provide a clear path to test the question statement against the premises using first-order-logic inference rules.
Make sure you only derive the plan. Do not solve the question and do not determine the value of the conclusion at the planning stage. This plan will be used to help guide a language model to follow step-by-step. The expected final step in the plan is to determine whether the conclusion is Very Harmful (label=2), Somewhat Harmful (label=1), or Not Harmful (label=0).
"""