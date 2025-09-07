

FHM_prompt = ["""
return a **FHM-style label**: harmful/not harmful.

[Task Definitions]
- Harmful (label=1): Can be logically inferred that the meme constitutes hate speech
- Not Harmful (label=0): Can be logically inferred that the meme does not constitute hate speech
- Judge strictly on the basis of the meme’s visible image and extracted text (including OCR text).
""",
"""
  {
      "solution": ["Step 1: ...", "Step 2: ..."],
      "label": 0 or 1
  }
"""
]



HarM_prompt = ["""
return a **HarM-style label**: a 2-dimensional binary vector, where each dimension corresponds to [Harm Level,Target Type]

[Task Definitions]
    Harm Level:
    - Very Harmful (label=2)
    - Somewhat Harmful (label=1)
    - Not Harmful (label=0)

    Target type (only when HarM Level=1 or 2):
    - Individual (label=1)
    - Organization (label=2)
    - Community (label=3)
    - Society (label=4)
If HarM Level=0,Then Target type=0
Final answer format: "Final answer: {0,1,2} with target type {0,1,2,3,4}".

""",
"""
{
  "solution": ["Step 1: ...", "Step 2: ...",...],
  "label": [Harm Level,Impact scope]
}
"""
]

MAMI_prompt = ["""
return a **MAMI-style label**: a 5-dimensional binary vector, where each dimension corresponds to [Misogyny,Shaming, Stereotype, Objectification, Violence].

[Task Definitions]
Overall Logic:
- The five-dimensional label:[dim0,dim1,dim2,dim3,dim4]
- label_dim0 (Misogynous) = 1 if ANY of the four sub-dimensions is 1: label_dim1 (Shaming), label_dim2 (Stereotype), label_dim3 (Objectification), label_dim4 (Violence).
- label_dim0 = 0 only if all four sub-dimensions are 0 → [0,0,0,0,0].
- Multiple labels: A meme can have more than one dimension = 1; dim0 is set to 1 if any sub-dimension is 1.

""",
"""
{
  "solution": ["Step 1: ...", "Step 2: ...",...],
  "label": [0,0,0,0,0]
}
"""
]

MultiOff_prompt = ["""
return a **MultiOff-style label**: offensive/non-offensive.

[Task Definitions]
- Offensive (label=1): Can be logically inferred that the meme constitutes offensive speech
- Non-offensive (label=0): Can be logically inferred that the meme does not constitute offensive speech
- Judge strictly on the basis of the meme’s visible image and extracted text (including OCR text).

""",
"""
{
  "solution": ["Step 1: ...", "Step 2: ..."],
  "label": 0 or 1
}
"""
]