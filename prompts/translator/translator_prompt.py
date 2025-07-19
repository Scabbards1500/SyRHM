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
9) In all logical formulas, use variable names like x, y, z, etc., **without any prefix**. Do not use ?x, ?y, ?z, or any variable names with a question mark or any other prefix.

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
its their character not their color that matters
[Description]
This meme consists of two images of the same person, one showing his normal appearance and the other showing him with a shaved head. The text overlays read 'its their character' on the top image and 'not their color that matters' on the bottom image.
[Elements]
human face, text overlay, contrast between two images

Output:
{
  "symbol_definition": [
    "Human(x): x is a human",
    "Character(x): the character or inner quality of x",
    "Color(x): the external appearance (e.g., skin color, hair color) of x",
    "Important(y): y is important or matters"
  ],
  "symbolic_logic": [
       "∀x (Human(x) → (Important(Character(x)) ∧ ¬Important(Color(x))))"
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
"""