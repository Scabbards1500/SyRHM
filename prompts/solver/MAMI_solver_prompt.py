solver_prompt = """
        Requirements:
        1. **Do not repeat the plan**. Each step in your solution must apply reasoning grounded in the symbolic definitions and the translated premise.
        2. In each step, refer to **specific parts of the translated statement and premise**, and reason using formal logic operators (e.g., ∧, ∨, →, ∀, ∃, ¬).
        3. Identify whether the conditions defined in the premise are satisfied by the image’s description (e.g., whether a stereotype or objectification occurs).
        4. When referencing symbolic terms (e.g., “dishwasher”, “touching chest”), map them to higher-level social constructs (e.g., stereotype, sexual objectification) based on the definitions.
        5. After the steps, return a **MAMI-style label**: a 5-dimensional binary vector, where each dimension corresponds to [Misogyny,Shaming, Stereotype, Objectification, Violence].
        [Task Definitions]
        Overall Logic:
        - The five-dimensional label:[dim0,dim1,dim2,dim3,dim4]
        - label_dim0 (Misogynous) = 1 if ANY of the four sub-dimensions is 1:
          label_dim1 (Shaming), label_dim2 (Stereotype), label_dim3 (Objectification), label_dim4 (Violence).
        - label_dim0 = 0 only if all four sub-dimensions are 0 → [0,0,0,0,0].
        - Judge strictly on the basis of the meme’s visible image and extracted text (including OCR text).

        label_dim1 = Shaming:
            Definition:
            Directly humiliating, mocking, or degrading women or female subgroups (e.g., “girls,” “wives,” “mothers,” “female drivers”) in terms of personality, value, abilities, sexual behavior, or appearance.

            Includes:
            - Direct insults, mockery, or belittling of women.
            - Shame-based attacks on appearance, age, body shape, marital/parental status, career choice.
            - “Jokes” where the core humor is at women’s expense.

            Excludes:
            - Criticism of an individual unrelated to gender.
            - Parody or satire that clearly rejects the sexist message (clear anti-discrimination cues).
            - Neutral, factual discussion without derogatory tone.

            Signals:
            - Negative labels paired with “women,” “girls,” “she/her.”
            - Visuals showing women in humiliating or mocking situations.

        label_dim2 = Stereotype:
            Definition:
            Claiming or implying that women as a whole have fixed negative traits or abilities, or generalizing from a few cases to the group.

            Includes:
            - “All women/always/never” + negative trait (e.g., “can’t drive,” “are materialistic”).
            - Group generalizations linking women to incompetence, dishonesty, dependency.
            - Using pseudo-scientific or false data to assert inherent group inferiority.
            - Making women feel weak, childish, or brain-dead, and using words like "whore" and "dishwasher" are not necessarily discriminatory against women. At the same time, comparing women to dishwashers is often an objectification of women.

            Excludes:
            - Neutral, verifiable statistics without negative judgment.
            - Descriptions of specific subgroups without derogatory framing.
            - Satire that clearly subverts stereotypes.

            Signals:
            - Group quantifiers (women, girls, they) + absolutes (always, never, all).
            - Templates portraying women in fixed passive or dependent roles.

        label_dim3 = Objectification:
            Definition:
            Treating women as objects, tools, or decorations rather than autonomous individuals; reducing their value to appearance or sexual attractiveness.

            Includes:
            - Presenting women as items for consumption, trade, or possession.
            - Depicting women as “prizes” or “accessories.”
            - Replacing women with body parts and speaking of them as “things.”

            Excludes:
            - Neutral aesthetic presentation without possession/trade framing.
            - Self-presentation without group-level objectification.
            - Functional/medical imagery without sexual framing.

            Signals:
            - Commodification language (“price tag,” “upgrade,” “limited edition”).
            - Image composition focusing on sexualized body parts as objects.

        label_dim4 = Violence:
            Definition:
            Depicting, encouraging, or threatening violence, sexual violence, or killing directed at women or female subgroups; includes symbolic or humorous threats if targeted at women.

            Includes:
            - Depictions of physical/sexual assault or murder of women.
            - Calls to harm or punish women (“should hit them,” “get rid of them”).
            - Symbols or imagery implying harm to women.

            Excludes:
            - News or public-awareness images clearly opposing violence.
            - Fictional/game violence not gender-targeted.
            - Danger symbols without gender reference.

            Signals:
            - Weapons, injury, or threat language linked to “women” or “she/her.”
            - Command/wish verbs (“hit,” “kill,” “force”) targeting women.

        **Auxiliary Rules**:
        1. Direct vs. implied: Metaphors or coded jokes count if they clearly target women negatively.
        2. Quoting/irony: If the meme clearly mocks or rejects the sexist content, mark 0; if unclear, judge at face value.
        3. Individual vs. group: Attacks on an individual unrelated to her gender → 0; attacks relying on her being female → 1.
        4. Multiple labels: A meme can have more than one dimension = 1; dim0 is set to 1 if any sub-dimension is 1.
        5. Ambiguity: If evidence is insufficient, set all to 0.
        If evidence is insufficient or context ambiguous, all labels = 0.

        Respond in valid JSON format like this:
        {
          "solution": ["Step 1: ...", "Step 2: ..."],
          "label": [0,0,0,0,0]
        }
"""