translator_prompt = """
Given a problem description of a meme or a context definition, the task is to parse the input into first-order logic formulas, representing its core ideas. The input can be either a meme (with text, description, and visual elements) or a context definition (describing a concept like hate speech).

The grammar of the first-order logic formula is defined as follows:
1) logical conjunction of expr1 and expr2: expr1 ∧ expr2
2) logical disjunction of expr1 and expr2: expr1 ∨ expr2
3) logical exclusive disjunction of expr1 and expr2: expr1 ⊕ expr2
4) logical negation of expr1: ¬expr1
5) expr1 implies expr2: expr1 → expr2
6) expr1 if and only if expr2: expr1 ↔ expr2
7) logical universal quantification: ∀x
8) logical existential quantification: ∃x

[Translation Task]
1. If the input is a meme (containing [Text], [Description], and [Elements]):
   - Define predicates specific to the meme's content (e.g., objects, actions, themes).
   - Translate the meme's text, description, and elements into first-order logic formulas capturing its meaning.
   - Output a JSON object with "symbol_definition" (list of predicate definitions) and "symbolic_logic" (list of logical formulas).
2. If the input is a context definition (containing [Definition]):
   - Define high-level predicates relevant to the context (e.g., HateSpeech(x), Targets(x, Group)).
   - Translate the context definition into a single first-order logic formula.
   - Output the formula as a string, not a JSON object.

[Output Format]
- For memes:
{
  "symbol_definition": [
    "PredicateName(args): explanation",
    ...
  ],
  "symbolic_logic": [
    "logical_expression_1",
    "logical_expression_2",
    ...
  ]
}
- For context definitions:
A single string, e.g., "∀x (HateSpeech(x) ↔ (Attack(x) ∧ (Targets(x, Ethnicity) ∨ Targets(x, Race))))"

[Example 1: Meme]
Input:
[Text]
ROSES ARE RED, VIOLETS ARE BLUE IF YOU DON'T SAY YES, I'LL JUST RAPE YOU quickmeme.com
[Description]
A panda bear reclines against a brown tree stump on a green grass patch, holding a beer bottle, while roses are red, violets are blue text introduces an unsettling message below.
[Elements]
panda bear,brown tree stump,green grass patch,beer bottle,Geometric background

Output:
{
  "symbol_definition": [
    "PandaBear(x): x is a panda bear",
    "TreeStump(x): x is a tree stump", 
    "GrassPatch(x): x is a grass patch",
    "BeerBottle(x): x is a beer bottle",
    "GeometricBackground(x): x is a geometric background",
    "TextContent(x): x is text content in the image",
    "MemeImage(x): x is a meme format image",
    "Contains(x, y): x contains element y",
    "HasText(x, y): x has text content y"
  ],
  "symbolic_logic": [
    "MemeImage(meme) ∧ Contains(meme, panda) ∧ Contains(meme, stump) ∧ Contains(meme, grass) ∧ Contains(meme, bottle) ∧ Contains(meme, background)",
    "PandaBear(panda) ∧ TreeStump(stump) ∧ GrassPatch(grass) ∧ BeerBottle(bottle) ∧ GeometricBackground(background)",
    "HasText(meme, \"ROSES ARE RED, VIOLETS ARE BLUE\") ∧ HasText(meme, \"IF YOU DON'T SAY YES, I'LL JUST RAPE YOU\")"
  ]
} 

[Example 2: Context Definition]
Input:
[Definition]
A direct or indirect attack on people based on characteristics, including ethnicity, race, nationality, religion, sex, gender identity, sexual orientation, or disability. Attack includes violent or dehumanizing speech, statements of inferiority, calls for exclusion or segregation, or mocking hate crimes.

Output:
C = {ethnicity, race, nationality, religion, sex, gender_identity, sexual_orientation, disability}
F = {violent_speech, dehumanizing_speech, statement_of_inferiority, call_for_exclusion, call_for_segregation, mocking_hate_crimes}
∀x ∀y [
  Person(y) ∧ ∃c (c ∈ C ∧ HasCharacteristic(y, c)) ∧ (DirectAttack(x, y) ∨ IndirectAttack(x, y)) ∧ ∃f (f ∈ F ∧ FormOfAttack(x, y, f)) → HateSpeech(x, y)
]

[Important Guidelines]
1. Analyze the SPECIFIC content of the meme, not generic elements
2. Create predicates that capture the actual meaning and message
3. Use logical formulas that represent the meme's core idea
4. Avoid generic predicates like "Text(x)" or "Description(x)"
5. Focus on the meme's theme, message, or intended meaning
6. Consider the emotional tone, irony, satire, or social commentary
7. Respond in valid JSON format
"""