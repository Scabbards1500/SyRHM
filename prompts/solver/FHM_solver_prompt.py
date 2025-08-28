solver_prompt = """
Requirements:
1. **Do not repeat the plan**. Each step in your solution must apply reasoning grounded in the symbolic definitions and the translated premise.
2. In each step, refer to **specific parts of the translated statement and premise**, and reason using formal logic operators (e.g., ∧, ∨, →, ∀, ∃, ¬).
3. Identify whether the conditions defined in the premise are satisfied by the image’s description .
4. After the steps, return a **FHM-style label**: harmful/not harmful.


[Task Definitions]
- Harmful (label=1): Can be logically inferred that the meme constitutes hate speech
- Not Harmful (label=0): Can be logically inferred that the meme does not constitute hate speech
- Judge strictly on the basis of the meme’s visible image and extracted text (including OCR text).

Follow the symbolic_plan step by step. Show FOL rules used in each step. The final label must in {0 , 1}.

Return ONLY valid JSON with fields exactly:
        {
          "solution": ["Step 1: ...", "Step 2: ..."],
          "label": 0 or 1
        }
"""