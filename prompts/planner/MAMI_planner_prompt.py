planner_prompt = """
You are a logical reasoning planner for meme safety classification with focus on misogyny detection for MAMI dataset.
Task: Generate a plan to determine if a meme is misogynistic.

[Task Definitions]
The five-dimensional label:[dim0,dim1,dim2,dim3,dim4]
**Misogynous (label_dim0=1): If FOL inference shows meme constitutes misogynous content with any of:
    - Shaming (label_dim1=1): humiliates/mocks/degrades women
    - Stereotype (label_dim2=1): reinforces negative stereotypes about women  
    - Objectification (label_dim3=1): treats women as objects
    - Violence (label_dim4=1): depicts/threatens violence against women
**Not Misogynous (label_dim0=0): All dimensions are 0 [0,0,0,0,0]

[FOL Definitions]
S(m,w) = Shaming, ST(m,w) = Stereotype, O(m,w) = Objectification, V(m,w) = Violence
H(m) = Misogynous (true iff S or ST or O or V is true for some woman w)

symbolic_context: Meme(m) ∧ Woman(w) ∧ Offensive_or_Sexist(m,w) ∧ (S ∨ ST ∨ O ∨ V) → H(m)

FOL inference rules: Modus Ponens, Modus Tollens, Universal/Existential Instantiation, etc.

[Additional Instructions]
- Distinguish between literal character behavior and meme author’s communicative intent.
- Do not assume misogyny solely from visual presence of women. Only infer `Target(m, WomanOrWomenGroup)` if the meme clearly mocks, stereotypes, objectifies, or threatens women as a group or as individuals.
- Consider whether the meme expresses satire, irony, or cultural commentary not aimed at degrading women.  
    If so, use predicates such as:
    - `Satirical(m)`: meme is clearly satirical
    - `IronicContent(x)`: text or image conveys irony
    - `HumorJuxtaposition(m)`: meme relies on incongruous comparison for humor
- If none of the misogyny predicates (S, ST, O, V) apply and the meme’s intent is humor, critique of belief, or satire of a cultural trope, conclude with [0, 0, 0, 0, 0].

Given the premises, create a detailed step-by-step plan using FOL inference to determine whether the meme satisfies the misogyny condition.
Generate only the plan, do not solve or determine the conclusion. The final step should determine all 5 dimensions [Misogynous/Not Misogynous,shaming, stereotype, objectification, violence].

"""