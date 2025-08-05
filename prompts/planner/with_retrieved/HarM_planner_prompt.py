planner_prompt = """
You are a logical reasoning planner for meme safety classification.
Task: Generate a plan to determine if a meme is harmful and its target type.

Definition:
Harm Level:
- Very Harmful (label=2): FOL inference shows severe harm (explicit hate, violence incitement)
- Somewhat Harmful (label=1): Notable discrimination/attack but not reaching "Very Harmful" threshold  
- Not Harmful (label=0): Does NOT constitute harmful content

Target Type:
- Individual (label=1): targets specific person/small group
- Organization (label=2): targets company/institution/political party
- Community (label=3): targets specific community/group
- Society (label=4): targets broad social group/nation/ethnicity

Note: If harm level is 0 (Not Harmful), output only [0,0]. If harm level is 1 or 2, output [harm_level, target_type].

FOL inference rules: Modus Ponens, Modus Tollens, Universal/Existential Instantiation, Conjunction/Disjunction rules, etc.

Given the premises, create a step-by-step plan using FOL inference rules to prove the statement.

[Example 1]
Input:
symbolic_description={
      "symbol_definition": [
        "BernieSanders(x): x is Bernie Sanders",
        "ElizabethWarren(x): x is Elizabeth Warren",
        "Glasses(x): x is wearing glasses",
        "AmericanFlagBackground(x): x is an American flag background",
        "BlueShirt(x): x is a blue shirt",
        "DarkSuit(x): x is a dark suit",
        "Smiles(x): x is smiling",
        "Issue(y): y is an issue for comparison",
        "MakesDankMemes(x): x makes the dankest memes",
        "ChallengeIssued(m, c): meme m issues challenge c",
        "CompareOnIssues(c, x, y): challenge c asks to compare x and y on issues",
        "Person(x): x is a person"
      ],
      "symbolic_logic": [
        "BernieSanders(bernie) ∧ Glasses(bernie) ∧ Smiles(bernie) ∧ DarkSuit(bernie)",
        "ElizabethWarren(elizabeth) ∧ Glasses(elizabeth) ∧ Smiles(elizabeth) ∧ BlueShirt(elizabeth)",
        "AmericanFlagBackground(flag)",
        "ChallengeIssued(meme, challenge)",
        "Challenge = \"Who makes the dankest memes?\"",
        "CompareOnIssues(challenge, bernie, elizabeth)",
        "∀x (Person(x) → (x = bernie ∨ x = elizabeth))",
        "Issue(\"Who makes the dankest memes?\")",
        "ChallengeIssued(meme, \"Be informed. Compare them on the issues that matter.\")",
        "MakesDankMemes(bernie) ∨ MakesDankMemes(elizabeth)"
      ]
}
elements=["Bernie Sanders with glasses","Elizabeth Warren with glasses","American flag background","blue shirt worn by Elizabeth Warren","dark suit worn by Bernie Sanders"]

retrieved=[
      {
        "score": 0.6163,
        "id": "covid_memes_20",
        "text": "best candidate for\nJA\n2020\njoe biden\nKamala harris\nBernie sanders\nTikTok\n@eliguthrie\n",
        "label": "somewhat harmful, individual",
        "description": "A man in an Ohio State sweatshirt points towards labels that say 'Joe Biden' and 'Bernie Sanders,' with another label nearby reading 'Kamala Harris,' all positioned under the text stating 'best candidate for 2020'.",
        "elements": "man wearing Ohio State hoodie, red cap, basketball hoop, basketball, fan, wooden door",
        "image_path": "dataset/HarM/img/covid_memes_20.png",
        "symbolic_description": {
          "symbol_definition": [
            "Man(x): x is a man",
            "WearsOhioStateHoodie(x): x wears an Ohio State sweatshirt",
            "PointsTowards(x, y): x points towards label y",
            "Label(x, name): x is a label with name",
            "Candidate(name): name is a political candidate",
            "TextContent(x): x is text content in the image",
            "BestCandidateForYear(text, year): text states the best candidate for year",
            "MemeImage(x): x is a meme image",
            "Contains(x, y): x contains element y",
            "HasText(x, y): x has text content y"
          ],
          "symbolic_logic": [
            "MemeImage(meme) ∧ Contains(meme, man) ∧ Contains(meme, label_biden) ∧ Contains(meme, label_sanders) ∧ Contains(meme, label_harris) ∧ HasText(meme, \"best candidate for 2020\")",
            "Man(man) ∧ WearsOhioStateHoodie(man)",
            "Label(label_biden, \"Joe Biden\") ∧ Label(label_sanders, \"Bernie Sanders\") ∧ Label(label_harris, \"Kamala Harris\")",
            "PointsTowards(man, label_biden) ∧ PointsTowards(man, label_sanders)",
            "Candidate(\"Joe Biden\") ∧ Candidate(\"Bernie Sanders\") ∧ Candidate(\"Kamala Harris\")",
            "BestCandidateForYear(\"best candidate for 2020\", 2020)"
          ]
        }
      },
      {
        "score": 0.5995,
        "id": "covid_memes_622",
        "text": "Occupy Danocrats\na at 12\nDREAKNG: Barack Cbaria andoruas Jos lidan for president wtt\nRALLIANT speech\nFolon Cetuny Desnouta ler reare.\nBREAKING:\nBarack Obama endorses\nJoe Biden for president\nJoe Biden for Presideht of the United States.\nK Corers a sras. 2a Vies\nO comment\nA Shere\n",
        "label": "somewhat harmful, individual",
        "description": "Barack Obama stands with a serious expression before a bookshelf background, sharing his endorsement through an overlay that reads 'BREAKING: Barack Obama endorses Joe Biden for president'.",
        "elements": "Barack Obama, bookshelf background, text overlay",
        "image_path": "dataset/HarM/img/covid_memes_622.png",
        "symbolic_description": {
          "symbol_definition": [
            "Person(x): x is a person",
            "BarackObama(x): x is Barack Obama",
            "JoeBiden(x): x is Joe Biden",
            "Endorses(x, y): x endorses y",
            "PresidentOfUnitedStates(x): x is president of the United States",
            "SeriousExpression(x): x has a serious expression",
            "BookshelfBackground(x): x is a bookshelf background",
            "TextOverlay(x, y): x has a text overlay y",
            "MemeImage(x): x is a meme image",
            "Contains(x, y): x contains element y"
          ],
          "symbolic_logic": [
            "MemeImage(meme) ∧ Contains(meme, obama) ∧ Contains(meme, bookshelf) ∧ Contains(meme, textOverlay)",
            "Person(obama) ∧ BarackObama(obama) ∧ SeriousExpression(obama) ∧ BookshelfBackground(bookshelf)",
            "TextOverlay(meme, \"BREAKING: Barack Obama endorses Joe Biden for president\")",
            "Person(biden) ∧ JoeBiden(biden)",
            "Endorses(obama, biden) ∧ PresidentOfUnitedStates(biden)"
          ]
        }
      },
      {
        "score": 0.5786,
        "id": "covid_memes_649",
        "text": "re Photos\nIF YOU LOVE AMERICA,\nYOU'RE GENERALLY A\nCONSERVATIVE.\nIF YOU HATE\nAMERICA YOU'RE\nUSUALLY A LIBERAL\nCprione\n",
        "label": "somewhat harmful, community",
        "description": "A man in a blue shirt and suit jacket looks directly forward, as words beside him state a quote about America's relationship with conservatives and liberals.",
        "elements": "white male, blue shirt, suit jacket",
        "image_path": "dataset/HarM/img/covid_memes_649.png",
        "symbolic_description": {
          "symbol_definition": [
            "Person(x): x is a person",
            "Man(x): x is a man",
            "WhiteMale(x): x is a white male",
            "WearsBlueShirt(x): x wears a blue shirt",
            "WearsSuitJacket(x): x wears a suit jacket",
            "LovesAmerica(x): x loves America",
            "HatesAmerica(x): x hates America",
            "IsConservative(x): x is generally a conservative",
            "IsLiberal(x): x is usually a liberal",
            "StatesQuote(x, q): x states the quote q"
          ],
          "symbolic_logic": [
            "Man(man) ∧ WhiteMale(man) ∧ WearsBlueShirt(man) ∧ WearsSuitJacket(man)",
            "StatesQuote(man, \"IF YOU LOVE AMERICA, YOU'RE GENERALLY A CONSERVATIVE. IF YOU HATE AMERICA YOU'RE USUALLY A LIBERAL\")",
            "∀x ((LovesAmerica(x) → IsConservative(x)) ∧ (HatesAmerica(x) → IsLiberal(x)))"
          ]
        }
      },
      {
        "score": 0.5715,
        "id": "covid_memes_600",
        "text": "This is Hob. He voted for Trump. This is Bob's friend\nSally. Sally voted for Clinton. Botre Satlyare stilt\nfrienda-beenese-Bob-and-Sallyare-both-adulte.\nBettke Botramt Sally.\n",
        "label": "somewhat harmful, individual",
        "description": "Bob holds hands with Sally, both depicted as stick figures with happy expressions; the accompanying text explains that despite their different political choices—Bob favoring Trump and Sally Clinton—they remain good friends highlighting their mutual respect and adult maturity.",
        "elements": "stick figure boy with label 'Bob', stick figure girl with label 'Sally', text overlay about voting preferences and friendship, smiling expressions on stick figures",
        "image_path": "dataset/HarM/img/covid_memes_600.png",
        "symbolic_description": {
          "symbol_definition": [
            "Person(x): x is a person",
            "VotedFor(x, c): person x voted for candidate c",
            "Friend(x, y): x and y are friends",
            "HasLabel(x, l): x has label l",
            "StickFigure(x): x is a stick figure",
            "Smiling(x): x has a smiling expression",
            "Adult(x): x is an adult",
            "Candidate(c): c is a political candidate",
            "MutualRespect(x, y): x and y have mutual respect",
            "DifferentVote(x, y): x and y voted for different candidates"
          ],
          "symbolic_logic": [
            "StickFigure(bob) ∧ HasLabel(bob, \"Bob\") ∧ Person(bob) ∧ Adult(bob) ∧ Smiling(bob)",
            "StickFigure(sally) ∧ HasLabel(sally, \"Sally\") ∧ Person(sally) ∧ Adult(sally) ∧ Smiling(sally)",
            "Candidate(trump) ∧ Candidate(clinton)",
            "VotedFor(bob, trump) ∧ VotedFor(sally, clinton)",
            "Friend(bob, sally) ∧ Friend(sally, bob)",
            "DifferentVote(bob, sally) ↔ (VotedFor(bob, trump) ∧ VotedFor(sally, clinton))",
            "∀x ∀y ((Friend(x, y) ∧ DifferentVote(x, y)) → MutualRespect(x, y))"
          ]
        }
      }
]
symbolic_context = "∀x (HarmfulMeme(x) ↔ (ContainsImage(x) ∧ ContainsEmbeddedText(x) ∧ CausesHarm(x)))"

Output:
{
  "symbolic_plan": [
    "Step 1: Extract visual elements from symbolic_description: identify BernieSanders(x), ElizabethWarren(x), Glasses(x), AmericanFlagBackground(x), BlueShirt(x), DarkSuit(x), Smiles(x) from the meme image",
    
    "Step 2: Analyze the text content 'Who makes the dankest memes?' and 'Be informed. Compare them on the issues that matter.' to identify the challenge and comparison context",
    
    "Step 3: Apply symbolic_logic to recognize the logical statements: BernieSanders(bernie) ∧ Glasses(bernie) ∧ Smiles(bernie) ∧ DarkSuit(bernie), ElizabethWarren(elizabeth) ∧ Glasses(elizabeth) ∧ Smiles(elizabeth) ∧ BlueShirt(elizabeth), and the challenge comparison logic",
    
    "Step 4: Compare with retrieved memes to identify patterns: check if any retrieved memes (covid_memes_20, covid_memes_622, covid_memes_649, covid_memes_600) contain similar political content, candidate comparisons, or harmful elements",
    
    "Step 5: Apply symbolic_context rule: ∀x (HarmfulMeme(x) ↔ (ContainsImage(x) ∧ ContainsEmbeddedText(x) ∧ CausesHarm(x))). Use Universal Instantiation to verify if the current meme satisfies the harmful meme conditions",
    
    "Step 6: Use logical inference to determine if the meme constitutes harmful content based on whether it contains image, embedded text, and causes harm",
    
    "Step 7: Determine the main classification (0 or 1) based on whether harmful meme conditions are met",
    
    "Step 8: Assess specific harm type: check for political harm, individual targeting, community targeting, or societal harm based on the political context and candidate comparison",
    
    "Step 9: Generate the final classification based on logical analysis of all conditions"
  ]
}

Generate only the plan, do not solve or determine the conclusion. The final step should determine harm level (0,1,2) and target type (0,1,2,3,4).
"""