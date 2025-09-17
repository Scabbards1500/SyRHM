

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

2. Target Type (only applicable if Harm Level = 1 or 2):
   - 1 = Individual (content directly harms or insults a specific person)  
   - 2 = Organization (content targets a company, institution, or group with formal structure)  
   - 3 = Community (content harms or stigmatizes a group of people with shared identity, e.g., ethnic, religious, gender, or cultural groups)  
   - 4 = Society (content spreads misinformation or harmful narratives that could negatively affect the public at large or social stability)
   If Harm Level = 0, then Target Type must be 0.

Final answer format: "Final answer: {0,1,2} with target type {0,1,2,3,4}".
""",
"""
{
  "solution": ["Step 1: (evidence/reasoning)+answer...",
   "Step 2: (evidence/reasoning)+answer...",
   ...],
  "label": [Harm Level,Impact scope]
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