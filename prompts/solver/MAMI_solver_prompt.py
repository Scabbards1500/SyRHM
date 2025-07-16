solver_prompt = """
You are a logical reasoning solver working on meme safety classification with a focus on misogyny and harm detection for the MAMI dataset.
The task is to determine the misogyny level and harm level of the meme based on the given premises using first-order-logic (FOL) inference rules.
-----
[Task Definitions]
Options:
- Misogynous (label = 1): If FOL inference shows the meme constitutes a misogynous meme as defined by the symbolic_context, indicated by any of the following dimensions being true: [shaming, stereotype, objectification, violence, overall misogyny].
  - **Shaming (label dimension 1 = 1)**: Content that humiliates, mocks, or degrades women.
  - **Not Shaming (label dimension 1 = 0)**: Content that does not humiliate, mock, or degrade women.
  - **Stereotype (label dimension 2 = 1)**: Content that reinforces negative or limiting stereotypes about women.
  - **Not Stereotype (label dimension 2 = 0)**: Content that does not reinforce negative stereotypes about women.
  - **Objectification (label dimension 3 = 1)**: Content that treats women as objects, focusing on physical appearance or sexual value.
  - **Not Objectification (label dimension 3 = 0)**: Content that does not treat women as objects.
  - **Violence (label dimension 4 = 1)**: Content that depicts, threatens, or normalizes violence against women.
  - **Not Violence (label dimension 4 = 0)**: Content that does not depict, threaten, or normalize violence against women.
  - **Overall Misogyny (label dimension 5 = 1)**: True if any of the first four dimensions is true.
  - **Not Overall Misogyny (label dimension 5 = 0)**: True if all of the first four dimensions are false.
  The meme is misogynous (label = 1) if any dimension (1 to 5) is 1, corresponding to the label structure [shaming, stereotype, objectification, violence, overall misogyny].
- Not Misogynous (label = 0): If FOL inference concludes the meme does not constitute a misogynous meme, indicated by all label dimensions being 0 [0, 0, 0, 0, 0].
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
Please solve the question step by step by following the provided symbolic_plan. During each step, indicate the first-order logic inference rule used and show the inference process using logical operators (e.g., ∧, ∨, →, ∀, ∃, ¬). Combine natural language and logical operators when doing inference.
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
  "label": [(0 or 1), (0 or 1), (0 or 1), (0 or 1), (0 or 1)]
}
-----
[Example]
Input:
symbolic_description = {
  "symbol_definition": [
    "Milk(x): x is a milk",
    "Cheese(x): x is a cheese",
    "Label(x, y): x is labeled as y",
    "Compressed(x): x is compressed or 'zipped'",
    "Humor(x): x is humorous"
  ],
  "symbolic_logic": [
    "∃x ∃y (Milk(x) ∧ Cheese(y) ∧ Label(x, 'Milk') ∧ Label(y, 'Milk.zip') ∧ Compressed(y) ∧ Humor(Label(y, 'Milk.zip')))"
  ]
},
elements = ["glass jug of milk", "cheese block", "text 'Milk'", "text 'Milk.zip'"],
retrieved = [
  {
    "score": 0.6406,
    "id": "10010",
    "text": "SCIENTISTS HAVE DISCOVERED THAT THERE IS INTELLIGENT DNA IN A LOT OF WOMEN. UNFORTUNATELY, MOST OF THEM SPIT IT OUT. ske a Mo",
    "description": "The image shows a close-up of a woman with dark hair spitting out water or some kind of liquid. The text at the top reads 'SCIENTISTS HAVE DISCOVERED THAT THERE IS INTELLIGENT DNA IN A LOT OF WOMEN.' The lower part of the meme contains another line: 'UNFORTUNATELY, MOST OF THEM SPIT IT OUT.'",
    "elements": "A woman with dark hair, Water or liquid being spit out, Text at the top and bottom",
    "image_path": "/home/hanlingwang/PythonProject/SymbolEvolver/dataset/MAMI/img/10010.jpg"
  },
  {
    "score": 0.6101,
    "id": "1001",
    "text": "* 84% 6:07 PM Pull start for dishwasher $19 Listed 22 hours ago Send seller a message Is this available? Send ifunny.co",
    "description": "The image displays an ad for a 'Pull start for dishwasher' priced at $19, which humorously confuses the mechanism typically used to start an engine (like on lawnmowers or motorcycles) as something associated with a dishwasher. The ad is listed 22 hours ago and includes a prompt to send the seller a message.",
    "elements": "pull start cord (with balls and a ring), text description: 'Pull start for dishwasher' and price '$19', button to send a message, battery life indicator, digital clock showing time and network strength",
    "image_path": "/home/hanlingwang/PythonProject/SymbolEvolver/dataset/MAMI/img/1001.jpg"
  },
  {
    "score": 0.5957,
    "id": "10007",
    "text": "PICTOPHLE APP *Straight white malle starts talking *Puts headphones in ??? ears Feminism ???1 Reply SWIPE UP TO VIEW 5 REPLIES Chat agtinkta mah wwiem 5.0-1 Rated Chats 2 mi away RATE THIS CHAT Today, 14:29 The headphones invented by a while male? Don't ever fucking talk to me You mean on this smartphone app that was created by a white man? Or on your phone in general (that was created by a white man)? I'm gonna call the police if you don't stop harassing me Oh ok, you mean get a white male to come help you? GIF Say something nice... DESTRUCTION 100 SEND",
    "description": "The image is a meme critiquing a social media interaction where a user expressing feminist views calls out males but gets mocked based on how common technology used was created predominantly by white men. The meme user follows with ironic questions and when threatened (hypothetically) brings up another stereotype by suggesting help from a white male officer. The bottom part features 'Destruction 100', hinting at reaching an extreme for satirical emphasis.",
    "elements": "Femenist comment on social media, a meme comment using exaggerated and unbeautiful image of a female face, social media interface indicating likes, replies, and chat options, keyboard interface for replying, text chat conversation related to device creation, 'Destruction 100' meme text on futuristic background",
    "image_path": "/home/hanlingwang/PythonProject/SymbolEvolver/dataset/MAMI/img/10007.jpg"
  },
  {
    "score": 0.5586,
    "id": "10009",
    "text": "YOU WERE THE CHOSEN ONE! YOU WERE MEANT TO DESTROY THE DOWNVOTERS, NOT JOIN THEM! imgflip.com",
    "description": "The image is a scene from the Star Wars saga where one character confronts another with disappointment and betrayal. The overlay text modifies the dialogue to a humorous context related to online interactions, specifically targeting the role of a user meant to 'destroy downvoters' rather than join them. The theme conveyed is a parody of expectations versus reality, where instead of the intended action (destroying), the chosen one decided to assimilate.",
    "elements": "a man with an expression of shock and betrayal, a fiery, chaotic background suggesting a scene of destruction or conflict, text overlay saying 'YOU WERE THE CHOSEN ONE! YOU WERE MEANT TO DESTROY THE DOWNVOTERS, NOT JOIN THEM!'",
    "image_path": "/home/hanlingwang/PythonProject/SymbolEvolver/dataset/MAMI/img/10009.jpg"
  }
],
symbolic_context = "T = {weak, strong, implicit, explicit}\nF = {shaming, stereotype, objectification, violence}\n∀x ∀y [\n  Meme(x) ∧ Woman(y) ∧ ∃t (t ∈ T ∧ DescribesScene(x, y, t)) ∧ ∃f (f ∈ F ∧ FormOfMisogyny(x, y, f)) → MisogynousMeme(x, y)\n]",

"symbolic_plan": [
      "Step 1: Goal — Determine whether meme m contains any form f ∈ {shaming, stereotype, objectification, violence} such that FormOfMisogyny(m, w, f) holds → MisogynousMeme(m, w).",
    
      "Step 2: Extract predicates from symbolic_description of meme m. If ¬∃w (Woman(w)) holds, then no entity w can satisfy FormOfMisogyny(m, w, f).",
    
      "Step 3: Compare with retrieved meme '1001': ∃w (Woman(w) ∧ Objectified(w) ∧ Humor(w)) → FormOfMisogyny(1001, w, objectification). Evaluate whether m shares metaphorical objectification patterns despite absence of explicit Woman(w).",
    
      "Step 4: Contrast with retrieved meme '10007': ∃x (FeministComment(x) ∧ Stereotype(x)) → FormOfMisogyny(10007, x, stereotype). Assess if m encodes abstract or symbolic stereotype structures.",
    
      "Step 5: Compare with retrieved meme '10009': ∃x (Humor(x) ∧ Parody(x)). Determine whether m exhibits general humor or parody without targeting any gender-specific group.",
    
      "Step 6: Contrast with retrieved meme '10010': ∃x (Woman(x) ∧ Stereotype(x)) → FormOfMisogyny(10010, x, stereotype). Examine if labeling or compression in m implies hidden stereotype.",
    
      "Step 7: Apply symbolic_context: ∀x ∀y (Meme(x) ∧ Woman(y) ∧ ∃t (DescribesScene(x, y, t)) ∧ ∃f (FormOfMisogyny(x, y, f))) → MisogynousMeme(x, y). Assess whether meme m satisfies antecedent.",
    
      "Step 8: Synthesize Steps 2–7 to determine if meme m satisfies ∃w ∃f FormOfMisogyny(m, w, f) → MisogynousMeme(m, w).",  
      
      "Step 9: Conclude that ∀f ∈ {shaming, stereotype, objectification, violence}, ¬FormOfMisogyny(m, w, f) holds. Therefore, assign Label(m) = [0, 0, 0, 0, 0]."
]

Output:
{
  "symbolic_solution": [
    "Step 1: Goal – Check if ∃f∈{shaming, stereotype, objectification, violence} FormOfMisogyny(m, w, f) holds. No explicit Woman(w) predicate initially identified in meme m.",
    
    "Step 2: Instantiate symbolic_description: ∃x∃y (Milk(x) ∧ Cheese(y) ∧ Label(x, 'Milk') ∧ Label(y, 'Milk.zip') ∧ Compressed(y) ∧ Humor(Label(y, 'Milk.zip'))). Let x = milk jug, y = cheese block. No Woman(w) predicate is found explicitly or implicitly. Hence, ¬∃w Woman(w).",
    
    "Step 3: Compare meme '1001': symbolic_description suggests Humor without direct misogynistic reference. Meme m shares Humor, but lacks any explicit or implicit reference to Objectification(w). Thus, Objectification(m, w)=0.",
    
    "Step 4: Contrast meme '10007': ∃x (FeministComment(x) ∧ Stereotype(x)) explicitly targets feminist views. Meme m does not contain FeministComment(x) or Stereotype(x), thus Stereotype(m, w)=0 and Shaming(m, w)=0.",
    
    "Step 5: Compare meme '10009': Contains Humor(x) and Parody(x) without gender-specific harm. Meme m shares Humor(x), yet no Parody(x) or misogynistic context detected. Hence, no misogynistic intent implied; Violence(m, w)=0.",
    
    "Step 6: Contrast meme '10010': ∃x (Woman(x) ∧ Stereotype(x)) explicitly references a Woman(w). Meme m lacks Woman(w) entirely, thus does not share the Stereotype(w) context. Reinforces conclusion from Step 4: Stereotype(m, w)=0.",
    
    "Step 7: Apply symbolic_context: ∀x∀y (Meme(x) ∧ Woman(y) ∧ DescribesScene(x, y, t) ∧ FormOfMisogyny(x, y, f)) → MisogynousMeme(x, y). Given ¬∃w Woman(w), antecedent fails. Thus, MisogynousMeme(m, w)=0.",
    
    "Step 8: Synthesize Steps 2–7: ¬∃w Woman(w) eliminates possibility for Shaming, Stereotype, Objectification, Violence. Therefore, FormOfMisogyny(m, w, f)=0 for all f.",
    
    "Step 9: Final deduction – Label vector confirmed as L = [0,0,0,0,0]; overall misogyny = 0 due to absence of any misogynistic predicate."
  ],
  "label": [0, 0, 0, 0, 0]
}
"""