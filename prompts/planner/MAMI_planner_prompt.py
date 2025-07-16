planner_prompt = """
You are a logical reasoning planner working on meme safety classification with a focus on misogyny and harm detection for the MAMI dataset.
The task is to generate a plan for determining whether the meme is harmful or exhibits misogynistic content.

-----
The definition of the options are:
- Misogynous (label = 1): If from given premises (symbolic_description, symbolic_context, retrieved memes) it can be logically inferred, using first-order-logic (FOL) inference rules, that the meme constitutes a misogynous meme as defined by the symbolic_context. A meme is considered misogynous if it exhibits any of the following:
  - **Shaming (label dimension 1 = 1)**: Content that humiliates, mocks, or degrades women, targeting their behavior, appearance, or societal role (e.g., ridiculing a woman for her choices or implying inferiority).
  - **Not Shaming (label dimension 1 = 0)**: Content that does not humiliate, mock, or degrade women, lacking any intent or effect to shame them.
  - **Stereotype (label dimension 2 = 1)**: Content that reinforces negative or limiting stereotypes about women, such as portraying them as weak, emotional, or confined to traditional roles (e.g., assuming women are only caregivers).
  - **Not Stereotype (label dimension 2 = 0)**: Content that does not reinforce negative stereotypes about women, avoiding generalizations or biased portrayals.
  - **Objectification (label dimension 3 = 1)**: Content that treats women as objects, focusing on their physical appearance or sexual value rather than their personhood (e.g., reducing a woman to her body or sexual availability).
  - **Not Objectification (label dimension 3 = 0)**: Content that does not treat women as objects, respecting their individuality and avoiding sexualization.
  - **Violence (label dimension 4 = 1)**: Content that depicts, threatens, or normalizes physical, emotional, or sexual violence against women (e.g., threats of harm or violent imagery directed at women).
  - **Not Violence (label dimension 4 = 0)**: Content that does not depict, threaten, or normalize violence against women, avoiding any harmful intent or imagery.
  - **Overall Misogyny (label dimension 5 = 1)**: A comprehensive indicator that the meme is misogynistic if any of the first four dimensions (shaming, stereotype, objectification, violence) is true, reflecting a general misogynistic intent or impact.
  - **Not Overall Misogyny (label dimension 5 = 0)**: A comprehensive indicator that the meme is not misogynistic if all of the first four dimensions (shaming, stereotype, objectification, violence) are false, indicating no general misogynistic intent or impact.
  The meme is misogynous (label = 1) if any of these dimensions (1 to 5) is 1, corresponding to the label structure [shaming, stereotype, objectification, violence, overall misogyny].
- Not Misogynous (label = 0): If from the premises it can be logically inferred that the meme does not constitute a misogynous meme as defined by the symbolic_context, indicated by all label dimensions being 0 [0, 0, 0, 0, 0].
-----
[Task definitions]
S(m,w)  = Shaming
ST(m,w) = Stereotype
O(m,w)  = Objectification
V(m,w)  = Violence
H(m)    = Misogynous  (true iff S or ST or O or V is true for some woman w)

A meme is misogynous when symbolic_context yields
    Meme(m) ∧ Woman(w) ∧ Offensive_or_Sexist(m,w) ∧ (S ∨ ST ∨ O ∨ V) → H(m)
-----
The first-order-logic inference rules include but are not limited to: Modus Ponens, Modus Tollens, Generalization, Specialization, Conjunction, Elimination, Transitivity, Proof By Division Into Cases, Contradiction Rule, and etc.
-----
Given the premises, can you derive a step by step plan that can use the premises and first-order-logic inference rule to infer new knowledge if needed, in order to prove the statement? You can start with identifying the goal and break down the necessary logical inference step by step.
-----
[Example 1]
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
symbolic_context = "T = {weak, strong, implicit, explicit}\nF = {shaming, stereotype, objectification, violence}\n∀x ∀y [\n  Meme(x) ∧ Woman(y) ∧ ∃t (t ∈ T ∧ DescribesScene(x, y, t)) ∧ ∃f (f ∈ F ∧ FormOfMisogyny(x, y, f)) → MisogynousMeme(x, y)\n]"

Output:
{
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
}
Note: This plan should provide a clear path to test the question statement against the premises using first-order-logic inference rules.
Make sure you only derive the plan. Do not solve the question and do not determine the value of the conclusion at the planning stage. This plan will be used to help guide a language model to follow step-by-step. 
"""