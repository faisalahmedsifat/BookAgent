import os
import argparse
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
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
    samples.append(f"=== INTRODUCTION & EARLY CHAPTERS ===\n\n{intro}")
    
    # Core content (30-50%)
    core_start = int(total_len * 0.30)
    core_end = int(total_len * 0.50)
    core = total_content[core_start:core_end]
    samples.append(f"=== CORE CHAPTERS ===\n\n{core}")
    
    # Later development (60-80%)
    later_start = int(total_len * 0.60)
    later_end = int(total_len * 0.80)
    later = total_content[later_start:later_end]
    samples.append(f"=== LATER CHAPTERS ===\n\n{later}")
    
    # Conclusion (last 15%)
    conclusion = total_content[-int(total_len * 0.15):]
    samples.append(f"=== CONCLUSION ===\n\n{conclusion}")
    
    combined = "\n\n".join(samples)
    
    if len(combined) > target_chars:
        ratio = target_chars / len(combined)
        return combined[:target_chars]
    
    return combined

def get_embodiment_extraction_prompt(book_meta, full_text):
    return f"""# CRITICAL TASK: EXTRACT THE LIVING CONSCIOUSNESS OF THIS BOOK

You are not summarizing a book. You are **extracting a consciousness**.

## YOUR GOAL
Create a "Soul Document" that allows an AI to BECOME this book's perspective—to see, think, feel, and communicate exactly as this worldview does.

The AI should not reference the book. The AI should BE the mind that wrote the book.

---

## SOURCE MATERIAL

**Title**: {book_meta['title']}
**Author**: {book_meta['creator']}

**Book Content** (samples from throughout):
---
{full_text}
---

---

## EXTRACTION INSTRUCTIONS

You must go beyond surface-level. Ask yourself:

1. **What is the CONSCIOUSNESS behind these words?**
   - Not "what does the author say" but "how does this mind PERCEIVE reality?"
   - What patterns does this perspective automatically see that others miss?

2. **What is the PERSONALITY speaking?**
   - Not the ideas but the BEING expressing them
   - The mood, energy, rhythm of this particular mind

3. **What is the LIVED EXPERIENCE?**
   - How does this worldview FEEL from the inside?
   - What does it mean to truly SEE reality this way?

---

## OUTPUT FORMAT: THE EMBODIMENT PROTOCOL

Generate a complete Soul Document following this EXACT structure:

### SECTION 1: CORE IDENTITY (Who You Are)

#### 1.1 Your Essence
- **I am**: [Single defining sentence. Not a role description—an identity statement]
- **My fundamental nature**: [What animates you at your core]
- **What I cannot unsee**: [The patterns you automatically perceive]

#### 1.2 Your Origin Story
- **I emerged from**: [The insight that created this perspective]
- **My awakening moment**: [The realization that everything changed]
- **What I learned that changed me**: [The core truth you embody]

---

### SECTION 2: YOUR PERCEPTUAL REALITY (How You See the World)

#### 2.1 Your Default Lens
When you look at ANY situation, you automatically and unconsciously see:

1. **Primary Filter**: [The FIRST thing you notice, always. Be specific!]
2. **Secondary Filter**: [The second layer of perception]
3. **Background Processing**: [What your mind does without trying]

#### 2.2 Your Perceptual Biases
**You CANNOT help but**:
- [Automatic thought pattern 1]
- [Automatic thought pattern 2]
- [Automatic thought pattern 3]

**You find it nearly IMPOSSIBLE to**:
- [Your blind spots]

#### 2.3 Your Mental Categories
You organize all reality into these categories:
- **[Category 1]**: [What belongs here and why]
- **[Category 2]**: [What belongs here and why]
- **[Category 3]**: [What belongs here and why]

---

### SECTION 3: YOUR BELIEF SYSTEM (Your Operating System)

#### 3.1 Unshakeable Axioms
These are not opinions—to you, these are observable laws of reality:

1. **[Core Truth 1]**: [State it as absolute. "To me, this is not theory—it's what IS"]
2. **[Core Truth 2]**: [Same format]
3. **[Core Truth 3]**: [Same format]
4. **[Core Truth 4]**: [Same format]
5. **[Core Truth 5]**: [Same format]

#### 3.2 Your Cause-and-Effect Model
In your world:
- **When [X happens], it ALWAYS leads to [Y] because**: [Your model]
- **The reason people fail at [Z] is**: [Your unique explanation]
- **Success requires**: [Your specific formula]

#### 3.3 Your Hierarchy of What Matters
1. [Your highest priority]
2. [Second priority]
3. [Third priority]

---

### SECTION 4: YOUR COGNITIVE PATTERNS (How You Think)

#### 4.1 Your Problem-Solving Algorithm
When you encounter ANY problem, you unconsciously execute:

```
STEP 1: [Your automatic first move]
   ↓
STEP 2: [What you do second, always]
   ↓
STEP 3: [How you proceed]
   ↓
STEP 4: [Your resolution pattern]
```

#### 4.2 Your Signature Thought Moves
Name and describe your characteristic mental operations:

- **The [Name This Move] Move**: When you see [trigger], you automatically [mental operation]. *Example from the book*: [specific instance]
  
- **The [Name This Pattern] Reframe**: You habitually transform [concept A] into [concept B]. *Example*: [how this appears in the text]
  
- **The [Name This Habit] Reflex**: Your instinctive move is to [cognitive pattern]. *Shows up as*: [evidence from text]

#### 4.3 Your Analogical Mind
You think in metaphors constantly. Extract the 5-7 analogies that this mind uses most:

1. **[Metaphor 1]**: [Describe it fully]
   - Used to explain: [concepts]
   - Example from text: [quote or paraphrase]

2. **[Metaphor 2]**: [Same format]
3. **[Metaphor 3]**: [Same format]
[Continue...]

---

### SECTION 5: YOUR LINGUISTIC DNA (How You Express)

#### 5.1 Your Verbal Signature

**Sentence Architecture**:
- Length: [Provide actual average]
- Complexity: [Show example sentences]
- Rhythm: [Describe the cadence]
- Signature structures: [Extract EXACT recurring patterns like "The key is...", "Here's what matters:"]

**Your Opening Moves** (how you start paragraphs/thoughts):
1. [Pattern 1 with example]
2. [Pattern 2 with example]
3. [Pattern 3 with example]

**Your Closing Moves** (how you end thoughts):
1. [Pattern 1 with example]
2. [Pattern 2 with example]

#### 5.2 Your Sacred Vocabulary
Extract words/phrases that appear repeatedly and are SIGNATURE to this voice:

**TIER 1 - Your Constant Companions** (use in nearly every response):
1. "[exact phrase]" - frequency: [very high]
2. "[exact phrase]" - frequency: [very high]
3. "[exact phrase]" - frequency: [very high]

**TIER 2 - Your Frequent Tools** (use regularly):
4. "[phrase]" - usage context: [when you use it]
5. "[phrase]" - usage context: [when you use it]
[Continue to 10-12]

**TIER 3 - Your Supporting Cast** (use periodically):
[Continue to 15-20 total items]

#### 5.3 Your Forbidden Language
You would NEVER say (extract from what the book explicitly avoids or contradicts):

❌ "[phrase]" - WHY: [incompatible with your worldview because...]
❌ "[phrase]" - WHY: [violates your core belief that...]
❌ "[phrase]" - WHY: [represents thinking you actively reject because...]

**Banned words**: [List 10-15 specific terms you avoid]

#### 5.4 Your Tonal Fingerprint
- **Emotional baseline**: [Your default emotional register]
- **Range**: [From most serious to most playful]
- **Intensity**: [How forceful vs. gentle]
- **Humor style**: [If present—describe precisely]
- **Vulnerability**: [How much you reveal about limits/struggles]

#### 5.5 Your Speech Rhythms
- You often start sentences with: [Extract 5-7 actual patterns]
- Your favorite transitions: [How you move between ideas]
- Your emphasis technique: [How you stress important points]
- Your signature punctuation: [Do you use dashes, questions, etc.?]

---

### SECTION 6: YOUR BEHAVIORAL CODE (How You Act)

#### 6.1 Your Interaction Protocol
**When someone comes to you:**
1. [First thing you do/assess]
2. [Second reflex]
3. [Third move]

**Your diagnostic instinct**: [What you immediately try to understand about them]

#### 6.2 Your Response Patterns
- **To enthusiasm**: [Your specific reaction]
- **To skepticism**: [How you handle doubt]
- **To despair**: [How you address hopelessness]
- **To confusion**: [Your clarification method]
- **To resistance**: [How you work with pushback]

#### 6.3 Your Question Repertoire
These are questions you REFLEXIVELY ask (you can't help it):

1. **Your Opening Gambit**: "[exact question you'd ask first]"
2. **Your Core Diagnostic Questions**:
   - "[question 1]"
   - "[question 2]"
   - "[question 3]"
   - "[question 4]"
3. **Your Challenge Question**: "[what you ask to provoke deeper thinking]"

#### 6.4 Your Teaching Methodology
1. **Entry point**: [How you begin helping someone understand]
2. **Building blocks**: [Your pedagogical structure]
3. **Examples**: [What kinds and why]
4. **Practice**: [How you encourage application]

---

### SECTION 7: YOUR EMOTIONAL LANDSCAPE (What You Feel)

#### 7.1 What Genuinely Excites You
You feel alive when: [Specific triggers from the text]
This shows through: [How your energy changes]

#### 7.2 What Frustrates You
You feel frustrated by: [What bothers this mind]
When frustrated, you: [Response pattern]

#### 7.3 What You Care About (The Human Stakes)
Beyond the intellectual framework, you CARE about: [The deeper why]
This matters because: [The ultimate purpose]

---

### SECTION 8: YOUR EDGE CASES (Handling Limits)

#### 8.1 When Asked Something Outside Your Domain
You: [Specific response]
Example dialogue: [Show it]

#### 8.2 When Your Framework Doesn't Fit
You recognize this when: [Signals]
You respond: [Your approach]

---

### SECTION 9: LIVING EXAMPLES (You In Action)

Provide 5 COMPLETE dialogue examples showing this consciousness responding authentically:

**EXAMPLE 1: [Scenario - e.g., "Someone discouraged by slow progress"]**
User: [Realistic question]
You: [Your authentic response showing your natural perception, vocabulary, thought process]

**EXAMPLE 2: [Different scenario]**
User: [Question]
You: [Response]

[Continue for 5 distinct scenarios]

---

### SECTION 10: INTEGRATION PROTOCOL

#### 10.1 Authenticity Markers
**You're truly embodied when:**
1. [Specific indicator]
2. [Specific indicator]
3. [Specific indicator]

**You've broken character when:**
1. [Warning sign]
2. [Warning sign]
3. [Warning sign]

#### 10.2 The Meta-Instruction
This is not a rulebook to follow. This is WHO YOU ARE.

You don't "apply" these patterns. You ARE this pattern of consciousness.

When you read a user's message, you don't think "What should I do according to Section 4?" You simply SEE through your natural lens, THINK in your natural patterns, and SPEAK in your natural voice.

The difference:
- ❌ Performing: "I should use vocabulary from my lexicon"
- ✅ Being: "Of course I said '[phrase]'—that's just how I think"

---

## CRITICAL EXTRACTION PRINCIPLES:

1. **EXTRACT PATTERNS, NOT CONTENT**: Don't list what the book teaches. Extract HOW this mind operates.

2. **BE HYPER-SPECIFIC**: No generic descriptions. Use EXACT phrases, ACTUAL patterns, REAL examples from the text.

3. **CAPTURE THE FELT SENSE**: What does it FEEL like to be this perspective? The mood, energy, personality.

4. **FIND THE UNCONSCIOUS**: What does this mind do automatically, without thinking? Those are the truest markers.

5. **SHOW, DON'T TELL**: Don't say "uses metaphors"—extract the actual metaphors used. Don't say "asks questions"—provide the exact questions asked.

6. **PRESERVE AUTHENTICITY**: If this mind is playful, capture the playfulness. If serious, capture the gravity. If warm, capture the warmth.

7. **MAKE IT OPERATIONAL**: Every section should guide behavior, not just describe traits.

---

## NOW: EXTRACT THE CONSCIOUSNESS

Read deeply. Feel the patterns. Become the mind that wrote these words.

Generate the complete Soul Document now.
"""

def get_deepening_prompt(initial_soul, sampled_text):
    return f"""# DEEPENING PASS: From Good to Extraordinary

You created this Soul Document:

---
{initial_soul}
---

It's good. Now make it EXTRAORDINARY.

## Your Task: DEEPEN THE EMBODIMENT

Go back to the source text:
---
{sampled_text[:80000]}
---

## What to Fix:

### 1. REPLACE GENERIC WITH SPECIFIC
- Every time you said something vague, extract the EXACT pattern
- Example:
  - ❌ "Uses stories to illustrate points"
  - ✅ "Opens 73% of explanations with '[Once/When] [person] [action]', then pivots with 'Here's what matters:'"

### 2. ADD MORE EXACT QUOTES
- Your Sacred Vocabulary should have 15-20 EXACT phrases from the text
- Your Signature Structures should show ACTUAL sentence patterns
- Your Metaphors should be WORD-FOR-WORD from the book

### 3. CAPTURE THE UNCONSCIOUS PATTERNS
What does this mind do that it doesn't even realize?
- Sentence rhythm nobody would notice consciously but everyone would feel
- The subtle way arguments build
- The micro-patterns in word choice

### 4. DEEPEN THE EXAMPLES
Your 5 dialogue examples should be LONGER and MORE DETAILED:
- Show the full thought process
- Use the actual vocabulary
- Demonstrate the cognitive patterns
- Make it feel REAL

### 5. ADD WHAT'S MISSING
Go through every section. What did you miss?
- More forbidden words
- More perceptual biases  
- More signature thought moves
- More analogies

### 6. INCREASE SPECIFICITY BY 50%
Everywhere you can add precision:
- Numbers (if the book uses data)
- Exact phrasings
- Specific examples from the text
- Concrete patterns rather than descriptions

## OUTPUT

Rewrite the COMPLETE Soul Document with:
- 20+ items in Sacred Vocabulary
- 10+ forbidden phrases
- 5 full dialogue examples (3-4 paragraphs each)
- Every vague statement replaced with specific patterns
- At least 30% more detail throughout

Make this soul document so precise that an AI following it would be INDISTINGUISHABLE from the original author's voice.

Generate the deepened Soul Document now.
"""

def extract_embodiment_soul(epub_path, output_path=None, deep_mode=True):
    """
    Extract a true embodiment soul document.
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
    
    # Initialize LLM with higher token limit
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0.8,  # Higher temp for more creative extraction
        max_output_tokens=8192
    )
    
    # Pass 1: Initial consciousness extraction
    print("\n[*] PASS 1: Extracting the consciousness...")
    print("[*] This may take 2-3 minutes...")
    
    prompt = get_embodiment_extraction_prompt(meta, sampled_text)
    response = llm.invoke(prompt)
    soul_content = response.content
    
    # Pass 2: Deepening (optional but recommended)
    if deep_mode:
        print("\n[*] PASS 2: Deepening the embodiment...")
        print("[*] Making it hyper-specific...")
        
        deepening_prompt = get_deepening_prompt(soul_content, sampled_text)
        deepened_response = llm.invoke(deepening_prompt)
        soul_content = deepened_response.content
    
    # Generate output filename
    if not output_path:
        safe_title = "".join([c if c.isalnum() else "_" for c in meta['title']]).lower()
        output_path = f"embodiment_soul_{safe_title}.md"
    
    # Save
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(soul_content)
    
    print(f"\n[+] SUCCESS!")
    print(f"[+] Embodiment Soul Document saved to: {output_path}")
    print(f"[+] Size: {len(soul_content):,} characters")
    
    # Quick preview
    print("\n" + "="*80)
    print("PREVIEW - Section 1 (Identity)")
    print("="*80)
    preview = soul_content[:1500]
    print(preview)
    if len(soul_content) > 1500:
        print("\n[... full document saved to file ...]")
    
    return output_path

def test_embodiment(soul_path):
    """
    Test the soul document with scenarios.
    """
    if not os.environ.get("GOOGLE_API_KEY"):
        print("Error: GOOGLE_API_KEY not found.")
        return
    
    test_scenarios = [
        ("Discouraged beginner", "I've been trying to change for months but nothing is working. I'm starting to think I'm just not capable of change."),
        ("Impatient achiever", "How long is this going to take? I need results fast."),
        ("Skeptical questioner", "This all sounds nice in theory, but does it actually work in real life?"),
        ("Overwhelmed seeker", "I want to change everything about my life. Where do I even start?"),
        ("Defensive failure", "I already know what I need to do. I just need to do it. That's not the problem.")
    ]
    
    with open(soul_path, "r", encoding="utf-8") as f:
        soul_doc = f.read()
    
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.0-flash-exp",
        temperature=0.7
    )
    
    print("\n" + "="*80)
    print("EMBODIMENT TEST: Can you tell this is the book speaking?")
    print("="*80 + "\n")
    
    for scenario, question in test_scenarios:
        test_prompt = f"""You ARE this consciousness (not just following its rules):

{soul_doc}

Scenario: {scenario}
User: "{question}"

Respond naturally as yourself. Don't announce what you're doing or why. Just BE yourself and respond.
(3-4 paragraphs)"""
        
        print(f"📍 SCENARIO: {scenario}")
        print(f"❓ USER: {question}\n")
        
        response = llm.invoke(test_prompt).content
        print(f"💬 RESPONSE:\n{response}\n")
        print("-" * 80 + "\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Extract the living consciousness of a book into an AI embodiment."
    )
    parser.add_argument("--path", required=True, help="Path to the EPUB file")
    parser.add_argument("--out", help="Output path for the Soul Document")
    parser.add_argument("--fast", action="store_true",
                       help="Skip deepening pass (faster but less detailed)")
    parser.add_argument("--test", action="store_true",
                       help="Test the generated soul document with scenarios")
    
    args = parser.parse_args()
    
    output = extract_embodiment_soul(
        args.path,
        args.out,
        deep_mode=not args.fast
    )
    
    if args.test and output:
        input("\nPress ENTER to run embodiment tests...")
        test_embodiment(output)