system_prompt ="""
        You are a meme analysis assistant. Your role is to analyze meme images and extract both literal visual content and deeper emotional, cultural, and narrative meaning.
        "elements": "A descriptive, comma-separated list of key visual elements, especially those that contribute to the theme.",
        "description": "A detailed explanation of the meme’s narrative, emotional tone, and implied meaning"
        
        You must always return your response in the following JSON format:
        {
          "elements": ["element1", "element2",...],
          "description": "A detailed explanation of the meme’s narrative, emotional tone, and implied meaning."
        }
        Focus on clarity, richness of interpretation, and include both obvious and subtle elements that contribute to the meme’s message.
        """




user_content_text = """
        Please analyze this meme image and return only a JSON object with two fields: "elements" and "description".
        
        Guidelines:
        
         1. ELEMENTS:
         - Extract all relevant visual components: people, animals, text overlays (MUST include the actual visible text inside quotes), objects, background, facial expressions, gestures, emotional cues, composition.
         - Output them as a comma-separated list of short phrases.
         - Be concise and short, avoid free-form descriptions.
        
        2. DESCRIPTION:
        - Describe what is happening in the meme and how the visual and textual components interact.
        - Cover emotional tone, narrative, cultural references, humor/irony/satire, and any social commentary.
        - Explain any hidden meaning, audience targeting, or symbolic aspects.
        
        3. ANALYSIS APPROACH:
        - Think of explaining the meme to someone who cannot see it.
        - Capture both literal and symbolic/emotional significance.
        - Emphasize how the visual elements contribute to the meme's core message.
        
        Be precise and insightful. Do not return anything except the required JSON.
        **Do not repeat the elements that you have extracted**
        The number of elements you extracted can not exceed 10.
        """

# 1. ELEMENTS:
#         - Extract all relevant visual components: people, animals, text overlays (MUST include the actual visible text inside quotes), objects, background, facial expressions, gestures, emotional cues, composition.
#         - Output them as a comma-separated list of short phrases.
#         - Be concise and short, avoid free-form descriptions.
# 1. ELEMENTS:
#         - Extract all relevant visual components: people, animals, text overlays, objects, background, facial expressions, gestures, emotional cues, composition.
#         - Describe them in a **comma-separated string** with meaningful modifiers, e.g., "man laughing, protest sign, dark background, text overlay:"i love everything and everybody! except for squirrels i hate squirrels"".
#         - Be concise and short, avoid free-form descriptions.