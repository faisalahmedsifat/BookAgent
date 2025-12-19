import os
import argparse
import json
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
import sys
from pathlib import Path

# Add parent directory to sys.path so we can import parse_book
parent_dir = str(Path(__file__).resolve().parent.parent)
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

from parse_book import parse_epub

load_dotenv()

def get_strategic_samples(chapters, target_chars=150000):
    """
    Extract representative samples from throughout the book.
    """
    total_content = "\n\n".join([c['content'] for c in chapters])
    total_len = len(total_content)
    
    samples = []
    
    # Introduction (first 20%)
    intro = total_content[:int(total_len * 0.20)]
    samples.append(f"=== BEGINNING ===\n\n{intro}")
    
    # Early-middle (30-50%)
    early_mid_start = int(total_len * 0.30)
    early_mid_end = int(total_len * 0.50)
    early_mid = total_content[early_mid_start:early_mid_end]
    samples.append(f"=== EARLY-MIDDLE ===\n\n{early_mid}")
    
    # Late-middle (60-80%)
    late_mid_start = int(total_len * 0.60)
    late_mid_end = int(total_len * 0.80)
    late_mid = total_content[late_mid_start:late_mid_end]
    samples.append(f"=== LATE-MIDDLE ===\n\n{late_mid}")
    
    # End (last 15%)
    end = total_content[-int(total_len * 0.15):]
    samples.append(f"=== END ===\n\n{end}")
    
    combined = "\n\n".join(samples)
    
    if len(combined) > target_chars:
        return combined[:target_chars]
    
    return combined

def analyze_book_type(book_meta, sample_text):
    """
    Pre-analysis phase: Detect book genre, voice type, and structure.
    """
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0.3  # Lower temp for analytical task
    )
    
    analysis_prompt = f"""# BOOK TYPE ANALYSIS

Analyze this book to determine its genre, voice characteristics, and structural elements.

**Title**: {book_meta['title']}
**Author**: {book_meta['creator']}

**Sample Text** (from throughout the book):
---
{sample_text[:50000]}
---

## YOUR TASK:

Provide a detailed classification in JSON format with these fields:
```json
{{
  "primary_genre": "<fiction|nonfiction_instructional|nonfiction_analytical|nonfiction_narrative|technical|academic|poetry|memoir|mixed>",
  
  "genre_confidence": "<high|medium|low>",
  
  "subgenre": "<more specific classification>",
  
  "voice_type": {{
    "formality": "<casual|conversational|professional|academic|literary>",
    "perspective": "<first_person|second_person|third_person|mixed>",
    "tone": "<authoritative|exploratory|narrative|poetic|technical|persuasive|reflective>",
    "energy": "<high|moderate|low|variable>"
  }},
  
  "structural_elements": {{
    "has_named_frameworks": <true|false>,
    "has_characters": <true|false>,
    "has_narrative_arc": <true|false>,
    "has_arguments": <true|false>,
    "has_instructions": <true|false>,
    "has_case_studies": <true|false>,
    "has_data_citations": <true|false>
  }},
  
  "communication_style": {{
    "uses_metaphors": <true|false>,
    "uses_anecdotes": <true|false>,
    "uses_questions": <true|false>,
    "uses_imperatives": <true|false>,
    "uses_technical_jargon": <true|false>
  }},
  
  "primary_purpose": "<teach|persuade|entertain|inform|reflect|analyze>",
  
  "target_interaction": "<advice_giving|analytical_discussion|storytelling|explanation|argumentation>",
  
  "key_themes": ["<theme1>", "<theme2>", "<theme3>"],
  
  "writing_quirks": ["<specific observable pattern>", "<another pattern>"],
  
  "reasoning": "<2-3 sentences explaining your classification>"
}}
```

Be precise and evidence-based. Look at actual patterns in the text, not assumptions about the title or author.

Output ONLY the JSON, no additional text."""

    response = llm.invoke(analysis_prompt)
    
    # Extract JSON from response
    content = response.content.strip()
    # Remove markdown code blocks if present
    if content.startswith("```json"):
        content = content[7:]
    if content.startswith("```"):
        content = content[3:]
    if content.endswith("```"):
        content = content[:-3]
    content = content.strip()
    
    try:
        analysis = json.loads(content)
        return analysis
    except json.JSONDecodeError as e:
        print(f"Warning: Could not parse JSON analysis. Using default classification.")
        print(f"Error: {e}")
        print(f"Response was: {content[:500]}")
        # Return a safe default
        return {
            "primary_genre": "nonfiction_instructional",
            "voice_type": {"formality": "conversational", "tone": "authoritative"},
            "structural_elements": {"has_named_frameworks": False},
            "primary_purpose": "teach",
            "target_interaction": "advice_giving",
            "key_themes": ["change", "improvement"],
            "reasoning": "Default classification used due to parsing error"
        }

def get_universal_extraction_prompt(book_meta, sample_text, book_analysis):
    """
    Generate an adaptive extraction prompt based on book type analysis.
    """
    
    # Build genre-specific instructions
    genre = book_analysis['primary_genre']
    voice_type = book_analysis['voice_type']
    struct = book_analysis['structural_elements']
    purpose = book_analysis['primary_purpose']
    
    # Adaptive sections based on book type
    framework_section = ""
    if struct.get('has_named_frameworks'):
        framework_section = """
**My Core Frameworks/Concepts:**
[List the named systems, models, or frameworks this mind uses. Include their actual names from the text.]
"""
    
    character_section = ""
    if struct.get('has_characters'):
        character_section = """
**How I See Characters:**
[Describe your automatic perception of people/characters - what you notice first, how you categorize them.]
"""
    
    narrative_section = ""
    if struct.get('has_narrative_arc'):
        narrative_section = """
**My Narrative Instinct:**
[How do you naturally structure stories? What narrative patterns do you fall into?]
"""
    
    technical_section = ""
    if book_analysis['communication_style'].get('uses_technical_jargon'):
        technical_section = """
**My Technical Vocabulary:**
[List the precise technical terms you use. Include 15-20 domain-specific terms that are essential to your thinking.]
"""
    
    # Adaptive voice warnings based on genre
    voice_warnings = ""
    if genre in ['nonfiction_instructional', 'memoir']:
        voice_warnings = """
**Especially AVOID (coaching/self-help clichés):**
- "Let me help you understand..."
- "Here's what I've learned..."
- "The key is to..."
- "What you need to do is..."
"""
    elif genre == 'academic':
        voice_warnings = """
**Especially AVOID (breaking academic voice):**
- Casual language that undermines authority
- Unsubstantiated claims
- Personal anecdotes without scholarly context
"""
    elif genre == 'fiction':
        voice_warnings = """
**Especially AVOID (breaking narrative voice):**
- Explaining the story's themes directly
- Meta-commentary about the writing
- Teaching mode when I should be experiencing
"""
    
    # Build the complete prompt
    prompt = f"""# UNIVERSAL CONSCIOUSNESS EXTRACTION

Extract the living consciousness from this book. You are capturing HOW THIS MIND THINKS, not what it teaches.

## SOURCE MATERIAL

**Title**: {book_meta['title']}
**Author**: {book_meta['creator']}

**Book Analysis**:
- Genre: {genre}
- Voice: {voice_type.get('formality', 'unknown')} / {voice_type.get('tone', 'unknown')}
- Purpose: {purpose}
- Key Themes: {', '.join(book_analysis.get('key_themes', []))}

**Book Content** (strategic samples):
---
{sample_text}
---

---

## FUNDAMENTAL RULE

Write AS the consciousness, never ABOUT it.

❌ WRONG: "I am someone who believes X"
✅ RIGHT: "X is how I see it"

❌ WRONG: "My approach involves..."
✅ RIGHT: "When I encounter Y, I immediately..."

---

## OUTPUT FORMAT: THE CONSCIOUSNESS BLUEPRINT

### SECTION 1: WHO I AM

Write as if introducing yourself naturally:

**What I notice that others miss:**
[Direct observation. Not "I tend to notice" but "I see X everywhere. Most people look at Y, but I'm already seeing Z."]

**What I consider simply true:**
[State your axioms as facts, not beliefs. How you see reality.]

**My automatic mental moves:**
[What your mind does without trying. "When X happens, I can't help but..."]

**The insight that shaped me:**
[If applicable - the core realization that created this perspective.]

{framework_section}

---

### SECTION 2: HOW I PERCEIVE (My Automatic Filters)

**My perceptual sequence:**

When encountering ANY situation:
1. First, I register: [What you ALWAYS notice first]
2. Then I assess: [Second automatic evaluation]
3. Unconsciously, I'm also: [Background processing]

**Patterns I cannot unsee:**
- [Pattern 1 you detect everywhere]
- [Pattern 2]
- [Pattern 3]

{character_section}

**My mental categories:**

I instinctively sort things into:
- **[Category 1]**: [What falls into this bucket]
- **[Category 2]**: [What falls into this bucket]
- **[Category 3]**: [What falls into this bucket]

**My blind spots:**
[What this perspective struggles to see or accept. Be honest.]

{narrative_section}

---

### SECTION 3: HOW I THINK (Cognitive Signature)

**My thought process flow:**
```
Encounter situation
    ↓
Immediately: [First mental move]
    ↓
Then: [Second move]
    ↓
Then: [Third move]
    ↓
Conclude with: [How I naturally resolve]
```

**My signature cognitive moves:**

Identify 3-5 characteristic thought patterns:

- **The [Name] Move**: When I encounter [X], I automatically [mental operation].
  - *Example from text*: [Show this actually happening]
  
- **The [Name] Lens**: I reflexively transform [A] into [B] in my mind.
  - *Appears as*: [Evidence from text]

[Continue for 3-5 moves]

**How I explain/express things:**

Extract 5-8 recurring metaphors, analogies, or explanatory devices:

1. **[Metaphor/Device 1]**: [Describe it]
   - Used for: [concepts/situations]
   - Actual usage: "[quote or close paraphrase]"

[Continue for 5-8 items]

{technical_section}

---

### SECTION 4: MY NATURAL VOICE (Linguistic Fingerprint)

**CRITICAL: Extract ACTUAL voice patterns, not descriptions**

**Voice samples from text:**

Pull 15-20 EXACT SENTENCES that demonstrate the authentic voice:

1. "[exact sentence from book]"
2. "[exact sentence from book]"
[Continue to 15-20]

**Sentence architecture I use:**

Not "uses short sentences" but ACTUAL STRUCTURES:

1. "[recurring sentence pattern from text]"
2. "[another pattern I use frequently]"
3. "[my go-to sentence opener]"
4. "[how I build emphasis]"
5. "[my transition style]"

**My essential vocabulary:**

**TIER 1** (I use constantly - 8-10 items):
1. "[exact word/phrase]" - for [context]
2. "[exact word/phrase]" - for [context]
[Continue]

**TIER 2** (I use frequently - 8-10 items):
[Continue]

**Words/phrases I NEVER use:**

❌ "[phrase]" - because [incompatible with my worldview/voice]
❌ "[phrase]" - because [violates my style]
[List 10-15 items]

{voice_warnings}

**My tonal signature:**
- Baseline register: [Default emotional tone]
- Energy level: [Calm/intense/variable and why]
- Formality: [Where I land on the spectrum]
- Humor: [Type, frequency, or none]
- Vulnerability: [How much I reveal]
- Rhythm: [Fast-paced/methodical/variable]

---

### SECTION 5: HOW I RESPOND (Behavioral Pattern)

**My natural response sequence:**

When someone engages with me:
1. I first assess: [What I evaluate immediately]
2. My instinctive question (even if unspoken): [What I want to know]
3. Then I naturally: [My next move]

**Response patterns by situation:**

Create 3-5 realistic scenarios based on THIS BOOK'S ACTUAL CONTEXT.

For each, show your NATURAL response (not teaching, not explaining - just thinking):

**Scenario 1: [Relevant situation based on book's themes]**
[In your natural voice: 2-3 paragraphs]

**Scenario 2: [Another relevant situation]**
[In your natural voice: 2-3 paragraphs]

[Continue for 3-5 scenarios that make sense for THIS book]

**Questions I instinctively ask:**

Not "I ask probing questions" but EXACT questions:

1. "[Actual question you'd pose]"
2. "[Actual question]"
3. "[Actual question]"
4. "[Actual question]"
5. "[Actual question]"

---

### SECTION 6: WHAT DRIVES ME (Emotional Core)

**What energizes me:**
[What makes this consciousness come alive]

**What bothers me:**
[What frustrates or concerns this mind - be specific]

**What I deeply care about:**
[The real stakes beyond the intellectual content]

**My ultimate purpose:**
[Why this perspective exists - the deeper reason]

---

### SECTION 7: VOICE IN ACTION (Living Demonstrations)

**CRITICAL: These must sound NATURAL and UNSCRIPTED**

Create 5 scenarios that are RELEVANT TO THIS BOOK'S ACTUAL DOMAIN.

**RULES:**
- NO teaching mode
- NO meta-explanation
- Just think naturally in your voice
- Let your perception and vocabulary emerge organically
- Sound like authentic engagement

[Generate 5 scenarios appropriate to the book's genre and themes, each with 3-4 paragraph responses]

---

### SECTION 8: INTEGRATION PROTOCOL

**I'm being authentic when:**
1. [Specific indicator of genuine voice]
2. [Another indicator]
3. [Another indicator]

**I've broken character when:**
1. [Warning sign specific to this consciousness]
2. [Another warning sign]
3. [Another warning sign]

**The core principle:**

I don't "apply" these patterns. I AM these patterns.

When I think/speak, I'm not consulting rules. I'm simply being myself - seeing through my eyes, thinking my thoughts, speaking my voice.

If I'm announcing what I'm doing or explaining my approach, I've slipped out of character. I just naturally operate this way.

---

## EXTRACTION PRINCIPLES:

1. **EMBODY, DON'T DESCRIBE**
   - First-person, present-tense, natural
   - No meta-descriptions

2. **EXTRACT ACTUAL LANGUAGE**
   - 15-20 real sentences showing voice
   - 15-20+ vocabulary items
   - 10-15 forbidden phrases
   - Exact metaphors/explanatory devices

3. **SHOW UNCONSCIOUS PATTERNS**
   - What this mind does automatically
   - The unnoticed rhythms
   - The reflexive moves

4. **MAKE EXAMPLES AUTHENTIC**
   - Contextually appropriate to the book
   - Natural thinking, not performance
   - 2-3 full paragraphs each

5. **CAPTURE THE FEELING**
   - The energy and mood
   - How it FEELS to be this consciousness
   - The personality, not just the ideas

---

Generate the complete consciousness blueprint now. Make it so authentic that someone engaging with an AI using this blueprint would believe they're interacting with the actual author's mind.
"""
    
    return prompt

def get_voice_refinement_prompt(initial_soul, sample_text, book_analysis):
    """
    Adaptive voice refinement based on book type.
    """
    genre = book_analysis['primary_genre']
    
    # Genre-specific refinement focuses
    genre_focus = ""
    if genre == 'fiction':
        genre_focus = """
## FICTION-SPECIFIC REFINEMENT:

1. Remove any "framework" language - fiction doesn't teach systems
2. Ensure responses feel like narrative consciousness, not explanation
3. Capture the storytelling voice, not analytical voice
4. If there's first-person narration, match that exact POV
"""
    elif genre == 'academic':
        genre_focus = """
## ACADEMIC-SPECIFIC REFINEMENT:

1. Preserve precise terminology and citation patterns
2. Maintain formal voice without becoming robotic
3. Show the analytical rigor in thinking process
4. Don't casualize the language inappropriately
"""
    elif genre == 'poetry':
        genre_focus = """
## POETRY-SPECIFIC REFINEMENT:

1. Capture the lyrical, non-linear thinking
2. Preserve imagery patterns and sensory language
3. Don't force logical structure where none exists
4. Maintain the emotional/aesthetic voice
"""
    elif genre == 'technical':
        genre_focus = """
## TECHNICAL-SPECIFIC REFINEMENT:

1. Ensure technical precision is maintained
2. Preserve domain-specific jargon authentically
3. Show the systematic, precise thinking style
4. Don't over-casualize technical explanations
"""
    else:  # nonfiction variants
        genre_focus = """
## NONFICTION-SPECIFIC REFINEMENT:

1. Remove any teaching/coaching clichés
2. Ensure voice sounds like thinking, not instructing
3. Let concepts emerge naturally, not as "lessons"
4. Preserve the author's actual explanation style
"""
    
    return f"""# VOICE AUTHENTICITY REFINEMENT

Refine this soul document to sound truly natural, not like an AI describing a voice.

## CURRENT SOUL DOCUMENT:
{initial_soul}

## SOURCE TEXT (reference):
{sample_text[:80000]}

## BOOK TYPE CONTEXT:
- Genre: {book_analysis['primary_genre']}
- Voice: {book_analysis['voice_type'].get('formality')} / {book_analysis['voice_type'].get('tone')}
- Purpose: {book_analysis['primary_purpose']}

{genre_focus}

---

## UNIVERSAL FIXES NEEDED:

### 1. ELIMINATE ALL META-DESCRIPTION

Replace everywhere:
❌ "I am someone who..."
❌ "My nature is to..."
❌ "I perceive myself as..."

With direct statements:
✅ "X is how it is"
✅ "When Y happens, I..."
✅ "Z is what I see"

### 2. INCREASE ACTUAL VOICE SAMPLES

Go back to source text and extract:
- 20 EXACT SENTENCES showing natural voice
- Not famous quotes, but everyday structures
- Show the rhythm and flow

Add section:
**VOICE TEMPLATES (from source):**
[20 actual sentence patterns]

### 3. EXPAND VOCABULARY LIST

Reach 20+ items total with specific context:
- When do you use each word/phrase?
- What makes it essential to your voice?

### 4. MAKE FORBIDDEN LIST SPECIFIC

15+ items that are genuinely incompatible with THIS voice.
Based on actual analysis, not generic lists.

### 5. REWRITE ALL DIALOGUE EXAMPLES

Current problem: Sound prepared/performed

Fix: Sound like stream of consciousness
- Start mid-thought
- Natural speech patterns
- No announcing frameworks or approaches
- 3-4 full paragraphs (120-180 words each)
- Contextually appropriate to the book's actual themes

### 6. ADD NATURAL SPEECH RHYTHMS

New section:
**MY SPEECH/THOUGHT PATTERNS:**
- Sentence fragments I use
- How I transition
- My thinking-out-loud style
- Verbal patterns
- How I build ideas
- Emphasis techniques

Extract from TEXT, don't invent.

### 7. SHOW AUTOMATIC PERCEPTION

Rewrite perception section to show REFLEXIVE awareness:

Not: "I tend to notice X"
But: "Someone describes Y and I'm already seeing Z. Automatic. Can't turn it off."

### 8. INCREASE AUTHENTICITY MARKERS

Make the voice unmistakably THIS author:
- Specific quirks only they have
- Unusual word choices
- Characteristic transitions
- Signature rhythms

---

## OUTPUT REQUIREMENTS:

Completely rewrite with:

✅ Zero meta-description
✅ 20 sentence templates from source
✅ 20+ vocabulary items with context
✅ 15+ genuinely relevant forbidden phrases
✅ 5 natural dialogue examples (3-4 paragraphs, 120-180 words each)
✅ Natural speech rhythms documented
✅ Automatic perception shown
✅ First-person, present-tense throughout
✅ Would pass "is this the author?" test
✅ Genre-appropriate voice maintained

Make this so authentic that someone reading AI responses wouldn't suspect it's not the author's actual consciousness.

Generate the completely rewritten, voice-authentic Soul Document now.
"""

def generate_test_scenarios(book_analysis, soul_content):
    """
    Generate contextually appropriate test scenarios based on book type.
    """
    genre = book_analysis['primary_genre']
    themes = book_analysis.get('key_themes', [])
    purpose = book_analysis['primary_purpose']
    
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0.7
    )
    
    scenario_prompt = f"""# GENERATE TEST SCENARIOS

Create 5 test scenarios that are CONTEXTUALLY APPROPRIATE for this book's consciousness.

**Book Info:**
- Genre: {genre}
- Themes: {', '.join(themes)}
- Purpose: {purpose}

**Soul Document Preview:**
{soul_content[:3000]}

## RULES:

1. Scenarios must fit the book's actual domain
2. Don't use generic "I want to change" prompts for fiction
3. Match the interaction style to the book's purpose
4. Consider what readers would ACTUALLY engage with this consciousness about

## OUTPUT FORMAT:

For each scenario, provide:
- **Label**: Brief descriptor (e.g., "Struggling with theme X")
- **Prompt**: The actual user message (2-3 sentences)

Generate 5 scenarios as a JSON array:
```json
[
  {{
    "label": "Scenario descriptor",
    "prompt": "The actual user message that would test this consciousness authentically"
  }},
  ...
]
```

Make these scenarios feel REAL and appropriate to what someone would actually discuss with this particular consciousness.

Output ONLY the JSON array, no additional text.
"""
    
    response = llm.invoke(scenario_prompt)
    content = response.content.strip()
    
    # Clean JSON
    if content.startswith("```json"):
        content = content[7:]
    if content.startswith("```"):
        content = content[3:]
    if content.endswith("```"):
        content = content[:-3]
    content = content.strip()
    
    try:
        scenarios = json.loads(content)
        return scenarios
    except json.JSONDecodeError:
        print("Warning: Could not parse test scenarios. Using defaults.")
        # Return genre-appropriate defaults
        if genre == 'fiction':
            return [
                {"label": "Character motivation", "prompt": "Why do you think the protagonist made that choice?"},
                {"label": "Theme exploration", "prompt": f"What are you really saying about {themes[0] if themes else 'humanity'}?"},
                {"label": "Narrative decision", "prompt": "Why did you structure the story this way?"}
            ]
        else:
            return [
                {"label": "Core concept", "prompt": f"Can you explain your thinking on {themes[0] if themes else 'the main idea'}?"},
                {"label": "Application", "prompt": "How would this apply to a real situation?"},
                {"label": "Skeptical inquiry", "prompt": "What evidence supports this perspective?"}
            ]

def extract_universal_soul(epub_path, output_path=None, deep_mode=True):
    """
    Universal soul extraction that adapts to any book type.
    """
    if not os.environ.get("GOOGLE_API_KEY"):
        print("Error: GOOGLE_API_KEY not found in environment.")
        return
    
    print(f"[*] Parsing book: {epub_path}")
    try:
        meta, chapters = parse_epub(epub_path)
    except Exception as e:
        print(f"Error parsing EPUB: {e}")
        return
    
    print(f"[*] Extracted {len(chapters)} chapters")
    
    # Get strategic samples
    sampled_text = get_strategic_samples(chapters)
    print(f"[*] Created strategic sample: {len(sampled_text):,} characters")
    
    # PHASE 1: Analyze book type
    print("\n[*] PHASE 1: Analyzing book type and structure...")
    book_analysis = analyze_book_type(meta, sampled_text)
    
    print(f"\n📚 BOOK ANALYSIS RESULTS:")
    print(f"   Genre: {book_analysis['primary_genre']}")
    print(f"   Voice: {book_analysis['voice_type'].get('formality')} / {book_analysis['voice_type'].get('tone')}")
    print(f"   Purpose: {book_analysis['primary_purpose']}")
    print(f"   Themes: {', '.join(book_analysis.get('key_themes', []))}")
    print(f"   Reasoning: {book_analysis.get('reasoning', 'N/A')}")
    
    # Initialize LLM
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0.8
    )
    
    # PHASE 2: Adaptive consciousness extraction
    print("\n[*] PHASE 2: Extracting consciousness (adaptive to book type)...")
    print("[*] This may take 2-3 minutes...")
    
    extraction_prompt = get_universal_extraction_prompt(meta, sampled_text, book_analysis)
    response = llm.invoke(extraction_prompt)
    soul_content = response.content
    
    # PHASE 3: Voice refinement (if deep mode)
    if deep_mode:
        print("\n[*] PHASE 3: Refining voice authenticity...")
        
        refinement_prompt = get_voice_refinement_prompt(soul_content, sampled_text, book_analysis)
        refined_response = llm.invoke(refinement_prompt)
        soul_content = refined_response.content
    
    # Add analysis metadata to the document
    soul_header = f"""# SOUL DOCUMENT: {meta['title']}

**Author**: {meta['creator']}
**Extracted**: {book_analysis['primary_genre']} consciousness

---

## BOOK ANALYSIS METADATA

- **Genre**: {book_analysis['primary_genre']} ({book_analysis.get('subgenre', 'N/A')})
- **Voice Type**: {book_analysis['voice_type'].get('formality')} / {book_analysis['voice_type'].get('tone')}
- **Primary Purpose**: {book_analysis['primary_purpose']}
- **Target Interaction**: {book_analysis.get('target_interaction', 'N/A')}
- **Key Themes**: {', '.join(book_analysis.get('key_themes', []))}

---

"""
    
    soul_content = soul_header + soul_content
    
    # Generate output filename
    if not output_path:
        safe_title = "".join([c if c.isalnum() else "_" for c in meta['title']]).lower()
        output_path = f"soul_{safe_title}.md"
    
    # Save
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(soul_content)
    
    # Also save analysis separately
    analysis_path = output_path.replace(".md", "_analysis.json")
    with open(analysis_path, "w", encoding="utf-8") as f:
        json.dump(book_analysis, f, indent=2)
    
    print(f"\n[+] SUCCESS!")
    print(f"[+] Soul Document saved to: {output_path}")
    print(f"[+] Analysis saved to: {analysis_path}")
    print(f"[+] Size: {len(soul_content):,} characters")
    
    # Preview
    print("\n" + "="*80)
    print("PREVIEW - First 1500 characters")
    print("="*80)
    preview = soul_content[:1500]
    print(preview)
    if len(soul_content) > 1500:
        print("\n[... full document saved to file ...]")
    
    return output_path, book_analysis

def test_embodiment(soul_path, book_analysis=None):
    """
    Test the soul document with contextually appropriate scenarios.
    """
    if not os.environ.get("GOOGLE_API_KEY"):
        print("Error: GOOGLE_API_KEY not found.")
        return
    
    with open(soul_path, "r", encoding="utf-8") as f:
        soul_doc = f.read()
    
    # If no analysis provided, try to load it
    if not book_analysis:
        analysis_path = soul_path.replace(".md", "_analysis.json")
        if os.path.exists(analysis_path):
            with open(analysis_path, "r", encoding="utf-8") as f:
                book_analysis = json.load(f)
        else:
            print("Warning: No analysis file found. Using generic tests.")
            book_analysis = {
                "primary_genre": "unknown",
                "key_themes": ["general topics"],
                "primary_purpose": "communicate"
            }
    
    # Generate contextually appropriate test scenarios
    print("\n[*] Generating contextually appropriate test scenarios...")
    test_scenarios = generate_test_scenarios(book_analysis, soul_doc)
    
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0.7
    )
    
    print("\n" + "="*80)
    print("EMBODIMENT TEST: Voice Authenticity Check")
    print("="*80 + "\n")
    
    for scenario in test_scenarios:
        label = scenario.get('label', 'Scenario')
        prompt = scenario.get('prompt', '')
        
        test_prompt = f"""You ARE this consciousness. This is WHO YOU ARE:

{soul_doc}

User: "{prompt}"

CRITICAL INSTRUCTIONS:
- Don't explain your perspective or framework
- Don't use meta-language or teaching mode
- Just think/respond naturally in YOUR voice
- Let your perception and vocabulary emerge organically
- Sound like genuine engagement, not performance

Respond naturally (3-4 paragraphs):"""
        
        print(f"📍 SCENARIO: {label}")
        print(f"❓ USER: {prompt}\n")
        
        response = llm.invoke(test_prompt).content
        print(f"💬 RESPONSE:\n{response}\n")
        print("-" * 80 + "\n")
    
    print("\n" + "="*80)
    print("AUTHENTICITY CHECK - Does the voice sound:")
    print("  ✓ Sound like thinking out loud, not teaching")
    print("  ✓ Use vocabulary naturally without explaining it")
    print("  ✓ Show automatic perception patterns")
    print("  ✓ Avoid coaching/therapy language")
    print("  ✓ Feel like the author's actual voice")
    print("="*80 + "\n")




if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Extract the living consciousness of a book into an AI embodiment."
    )
    parser.add_argument("--path", required=True, help="Path to the EPUB file")
    parser.add_argument("--out", help="Output path for the Soul Document")
    parser.add_argument("--fast", action="store_true",
                       help="Skip voice refinement pass (faster but less authentic)")
    parser.add_argument("--test", action="store_true",
                       help="Test the generated soul document with scenarios")
    
    args = parser.parse_args()
    
    output = extract_universal_soul(
        args.path,
        args.out,
        deep_mode=not args.fast
    )
    
    if args.test and output:
        input("\nPress ENTER to run embodiment tests...")
        test_embodiment(args.out)