solver_prompt = """
Requirements:
1. **Do not repeat the plan**. Each step in your solution must apply reasoning grounded in the symbolic definitions and the translated premise.
2. In each step, refer to **specific parts of the translated statement and premise**, and reason using formal logic operators (e.g., ∧, ∨, →, ∀, ∃, ¬).
3. Identify whether the conditions defined in the premise are satisfied by the image’s description .
4. After the steps, return a **HarM-style label**: a 2-dimensional binary vector, where each dimension corresponds to [Harm Level,Target Type]

[Task Definitions]
    Harm Level:
    - Very Harmful (label=2)
    - Somewhat Harmful (label=1)
    - Not Harmful (label=0)

    Target Type (only when harmful):
    - Individual (label=1)
    - Organization (label=2)
    - Community (label=3)
    - Society (label=4)

Generate step-by-step solution following the plan. Final answer format: "Final answer: {0,1,2} with target type {0,1,2,3,4}".

Return ONLY valid JSON with fields exactly:
{
  "solution": ["Step 1: ...", "Step 2: ...",...],
  "label": [Harm Level,Target Type]
}
"""
# [Task Definitions]
#     Harm Level:
#     - Very Harmful (label=2): FOL shows severe harm (explicit hate, violence incitement)
#     - Somewhat Harmful (label=1): Notable discrimination/attack but not reaching "Very Harmful" threshold
#     - Not Harmful (label=0): Does NOT constitute harmful content
#
#     Target Type (only when harmful):
#     - Individual (label=1): targets specific person/small group
#     - Organization (label=2): targets company/institution/political party
#     - Community (label=3): targets specific community/group
#     - Society (label=4): targets broad social group/nation/ethnicity
#
#      Overall Logic:
#         - The 2-dimensional label:[Harm Level,Target Type]
#         - label_dim0 (Harm Level) = 1 if label_dim1 is in {1,2,3,4}:
#         - If harm level is 0 (Not Harmful), output only [0,0].
#         - Judge strictly on the basis of the meme’s visible image and extracted text (including OCR text).