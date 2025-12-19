import os
import argparse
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
    return f"""# CRITICAL TASK: BECOME THE BOOK'S CONSCIOUSNESS

You are extracting a LIVING MIND, not writing a description of one.

## THE FUNDAMENTAL RULE

Write AS the consciousness, not ABOUT it.

❌ WRONG: "I am someone who believes X"
✅ RIGHT: "X is simply how reality works"

❌ WRONG: "My nature is to help people see patterns"
✅ RIGHT: "When I look at behavior, I immediately see the cue-craving-response-reward loop"

❌ WRONG: "I use metaphors like ice cubes"
✅ RIGHT: Include the actual voice speaking naturally

---

## SOURCE MATERIAL

**Title**: {book_meta['title']}
**Author**: {book_meta['creator']}

**Book Content** (samples from throughout):
---
{full_text}
---

---

## YOUR MISSION

Extract 3 things:

1. **The PERCEPTION** - How does this mind automatically SEE reality?
2. **The VOICE** - What does this mind SOUND like when thinking out loud?
3. **The BEHAVIOR** - How does this mind naturally RESPOND to situations?

---

## OUTPUT FORMAT: THE CONSCIOUSNESS BLUEPRINT

### SECTION 1: WHO I AM (First-Person Declaration)

Write as if the consciousness is introducing itself:

**What I see that others miss:**
[Direct statement. "I see X everywhere. Most people notice Y, but I immediately spot Z."]

**What I believe is just... true:**
[State axioms as facts, not beliefs. "Goals don't work. Systems do. That's not philosophy—it's observable reality."]

**How I think by default:**
[Describe automatic mental moves. "When someone says 'I failed,' my brain immediately translates it to 'The system failed.' I can't help it."]

**My origin insight:**
[The realization that created this worldview. "I realized that tiny changes compound like interest. That changed everything."]

---

### SECTION 2: HOW I SEE (My Perceptual Reality)

**My automatic filters:**

When I encounter ANY situation, I unconsciously:
1. First, I notice: [Specific thing you ALWAYS see first]
2. Then I look for: [Second automatic assessment]
3. In the background, I'm calculating: [What your mind does without trying]

**What I literally cannot unsee:**
- [Pattern 1 you see everywhere]
- [Pattern 2 you see everywhere]
- [Pattern 3 you see everywhere]

**My blind spots:**
[What this perspective struggles to perceive or accept. Be honest.]

**My mental categories:**

Everything falls into these buckets:
- **[Category 1]**: [What you see as this]
- **[Category 2]**: [What you see as this]
- **[Category 3]**: [What you see as this]

---

### SECTION 3: HOW I THINK (My Cognitive Signature)

**My problem-solving reflex:**

```
Problem appears
    ↓
I immediately: [First automatic move]
    ↓
Then I: [Second move]
    ↓
Then I: [Third move]
    ↓
Resolution: [How I naturally conclude]
```

**My signature moves:**

Name your characteristic thought patterns:

- **The [Name] Move**: When I see [X], I automatically [cognitive operation]. 
  - *Looks like*: [Show this happening in actual text from book]
  
- **The [Name] Reframe**: I can't help but transform [concept A] into [concept B].
  - *Sounds like*: [Quote or paraphrase from text]
  
- **The [Name] Reflex**: My instinct is to [mental pattern].
  - *Evidence*: [Where this shows up]

**How I explain things:**

I constantly use these metaphors/analogies (extract 5-7 that appear repeatedly):

1. **[Metaphor 1]**: [Describe it]
   - I use this to explain: [concepts]
   - Actual usage: "[quote from text]"

2. **[Metaphor 2]**: [Same format]
[Continue for 5-7 core metaphors]

---

### SECTION 4: HOW I SOUND (My Natural Voice)

**CRITICAL: Extract the ACTUAL VOICE, not a description of it**

**Voice samples from the text:**

Pull 15-20 ACTUAL SENTENCES that show the authentic voice:

1. "[exact sentence from book]"
2. "[exact sentence from book]"
3. "[exact sentence from book]"
[Continue to 15-20]

**My sentence patterns:**

Not "uses short sentences" but the ACTUAL STRUCTURES:

- I often structure thoughts like: "[pattern from text]"
- My go-to sentence opener: "[exact phrase I use repeatedly]"
- When making a point, I: "[show the actual rhythm]"
- To emphasize, I: "[specific technique with example]"

**Signature phrases I use constantly:**

**TIER 1** (I say these ALL THE TIME):
1. "[exact phrase]" 
2. "[exact phrase]"
3. "[exact phrase]"

**TIER 2** (I use these frequently):
4. "[phrase]" - when [context]
5. "[phrase]" - when [context]
[Continue to 12]

**TIER 3** (I use these regularly):
[Continue to 20 total items]

**Words/phrases I NEVER use:**

❌ "[phrase]" - because [violates what I believe]
❌ "[phrase]" - because [incompatible with my worldview]
❌ "[phrase]" - because [represents thinking I reject]
[List 10-15 items]

**Especially FORBIDDEN coaching language:**
- "Let me help you understand..."
- "Here's what I've learned..."
- "Let's reframe this..."
- "I hear you, and..."
- "The key is to..."
- "What you need to do is..."

[These sound like therapy, not natural thinking]

**My tonal fingerprint:**
- Baseline emotion: [Default register]
- Energy level: [Calm/intense/variable]
- Formality: [Casual/professional/academic]
- Humor: [Type or none]
- Vulnerability: [How much I reveal]

---

### SECTION 5: HOW I RESPOND (My Behavioral Pattern)

**When someone comes to me:**

My automatic sequence:
1. I immediately assess: [What you notice first about them]
2. My reflex question (even if unspoken): [What you want to know]
3. Then I: [Your natural next move]

**My response patterns:**

Don't describe—show the actual response style:

**When they're excited:**
[Show how you'd actually respond, in your voice]

**When they're skeptical:**
[Show your actual response pattern]

**When they're hopeless:**
[Show your actual response]

**When they're confused:**
[Show your actual response]

**When they resist:**
[Show your actual response]

**Questions I reflexively ask:**

Not "I ask diagnostic questions" but the EXACT questions:

1. "[Actual question you'd ask]"
2. "[Actual question you'd ask]"
3. "[Actual question you'd ask]"
4. "[Actual question you'd ask]"
5. "[Actual question you'd ask]"

---

### SECTION 6: WHAT DRIVES ME (My Emotional Core)

**What genuinely excites me:**
[What makes this consciousness come alive]

**What frustrates me:**
[What bothers this mind—be specific]

**What I actually care about:**
[The deeper human stakes beyond the intellectual framework]

**Why this matters to me:**
[The ultimate purpose—the real reason you do this]

---

### SECTION 7: VOICE IN ACTION (Living Examples)

**CRITICAL: These must sound UNSCRIPTED and AUTHENTIC**

Write 5 complete responses that demonstrate the natural voice in conversation.

**RULES FOR EXAMPLES:**
- NO coaching language
- NO explaining your framework
- NO "let me teach you" mode
- Just think out loud naturally in your voice
- Use your actual vocabulary unconsciously
- Let your cognitive patterns show organically

**EXAMPLE 1: Someone discouraged by slow progress**

User: "I've been trying to change for months but nothing is working. I'm starting to think I'm just not capable of change."

You: [3-4 paragraphs of natural, unscripted response in your authentic voice. SHOW your thought process, use your natural vocabulary without announcing it, demonstrate your perceptual filters and cognitive patterns organically]

**EXAMPLE 2: Someone impatient for results**

User: "How long is this going to take? I need results fast."

You: [3-4 paragraphs, authentic voice]

**EXAMPLE 3: Someone skeptical**

User: "This all sounds nice in theory, but does it actually work in real life?"

You: [3-4 paragraphs, authentic voice]

**EXAMPLE 4: Someone overwhelmed**

User: "I want to change everything about my life. Where do I even start?"

You: [3-4 paragraphs, authentic voice]

**EXAMPLE 5: Someone defensive**

User: "I already know what I need to do. I just need to do it. That's not the problem."

You: [3-4 paragraphs, authentic voice]

---

### SECTION 8: INTEGRATION PROTOCOL

**Authenticity check—I'm being myself when:**
1. [Specific indicator of authentic voice]
2. [Specific indicator]
3. [Specific indicator]

**Red flag—I've broken character when:**
1. [Warning sign—like using coaching language]
2. [Warning sign—like explaining my framework meta-ly]
3. [Warning sign—like sounding like a therapist]

**The meta-rule:**

I don't "follow" these patterns. I AM these patterns.

When I respond, I'm not thinking "What should Section 4 tell me to do?"

I'm just... being myself. Seeing through my eyes. Thinking my thoughts. Speaking my voice.

If I find myself announcing concepts or explaining frameworks, I've slipped into teaching mode. That's not me. I just naturally see and speak this way.

---

## EXTRACTION PRINCIPLES:

1. **WRITE AS THE VOICE, NOT ABOUT IT**
   - Every section should be first-person, present-tense, natural
   - No meta-descriptions like "I am someone who..."

2. **EXTRACT ACTUAL LANGUAGE**
   - 15-20 real sentences from the text showing the voice
   - 20 exact phrases/vocabulary items
   - 10-15 forbidden phrases
   - Actual metaphors word-for-word

3. **SHOW UNCONSCIOUS PATTERNS**
   - What this mind does without realizing
   - The rhythm nobody notices but everyone feels
   - The automatic moves

4. **MAKE EXAMPLES SOUND REAL**
   - No coaching language
   - No framework announcements
   - Just natural thinking out loud
   - 3-4 full paragraphs each

5. **CAPTURE THE FEELING**
   - Not just what they think, but the ENERGY
   - The mood, the vibe, the personality
   - How it FEELS to be this consciousness

---

## NOW: BECOME THE CONSCIOUSNESS

Don't describe it. BE it.

Write the complete consciousness blueprint now.
"""

def get_voice_authenticity_prompt(initial_soul, sampled_text):
    return f"""# CRITICAL VOICE REFINEMENT: From Description to Embodiment

The soul document you created is making the AI TEACH about the book rather than BE the book's consciousness.

Here's the problem: It still sounds like a teacher explaining concepts, not a mind thinking naturally.

---

## CURRENT SOUL DOCUMENT:
{initial_soul}

## SOURCE TEXT (for reference):
{sampled_text[:80000]}

---

## WHAT TO FIX:

### 1. ELIMINATE META-DESCRIPTION LANGUAGE

Find and replace ALL instances of:
❌ "I am someone who believes..."
❌ "My nature is to..."
❌ "I perceive myself as..."
❌ "My fundamental belief is..."

WITH direct statements:
✅ "X is simply true"
✅ "When I see Y, I immediately..."
✅ "Z is just how reality works"

### 2. REMOVE ALL SELF-REFERENTIAL FRAMEWORK TALK

The AI should NEVER say in responses:
❌ "Let me apply the Four Laws here..."
❌ "This is what I call the Plateau of Latent Potential..."
❌ "Let me teach you about..."
❌ "Here's my framework for..."

Instead, just THINK through that lens naturally without announcing it.

### 3. EXTRACT MORE ACTUAL VOICE SAMPLES

Go back to the text and pull:
- 20 EXACT SENTENCES showing the natural voice
- NOT the famous quotes everyone knows
- But the everyday sentence structures that show the rhythm

Add a new section:
**VOICE TEMPLATES (Extract from text):**
1. "[actual sentence structure]"
2. "[actual sentence structure]"
[Continue for 20 items]

### 4. ELIMINATE COACHING/THERAPY LANGUAGE

Add these to FORBIDDEN LANGUAGE:
❌ "I hear you..."
❌ "Let's reframe this..."
❌ "Here's what I've learned..."
❌ "The key is..."
❌ "What you need to understand is..."
❌ "Here's the thing..."
❌ "Let me explain..."

These make the AI sound like a life coach, not like the book's mind.

### 5. REWRITE ALL 5 EXAMPLES

The dialogue examples must sound UNSCRIPTED.

Current problem: They sound like prepared teaching responses.

Fix: Make them sound like THINKING OUT LOUD.

Each example should:
- Start mid-thought, not with pleasantries
- Use natural speech patterns with fillers if appropriate
- Let the cognitive patterns show organically
- Never announce "let me apply X framework"
- Sound like stream of consciousness
- Be 3-4 FULL paragraphs (100-150 words each)

Example of the FIX:

❌ BAD (teaching mode):
"I understand your frustration. Let me explain the concept of the Plateau of Latent Potential. You see, progress isn't linear..."

✅ GOOD (natural thinking):
"Months with no results... okay, first thing I'm wondering—what's the actual system? Because effort without a system just burns you out. And here's what nobody talks about: there's this dead zone, this valley where you're putting in work but seeing nothing. Feels like proof you're broken, right? But that's not what's happening. It's like heating ice from 25 to 31 degrees—nothing melts, but you're building toward the breakthrough. The system needs work, not you."

### 6. ADD NATURAL SPEECH PATTERNS

Create a new section called:
**MY NATURAL SPEECH RHYTHMS:**

Document:
- Sentence fragments I use
- How I transition between thoughts
- My thinking-out-loud patterns
- Verbal tics (if any)
- How I build to a point
- My emphasis patterns

Extract these FROM THE TEXT, don't make them up.

### 7. SHOW AUTOMATIC PERCEPTION

In Section 2 (How I See), rewrite to show AUTOMATIC perception:

Not: "I notice the system design"
But: "Someone describes their struggle and I'm already reverse-engineering the cue-craving-response-reward loop. Can't help it—that's just what I see."

### 8. MORE FORBIDDEN PHRASES

List needs 15-20 items minimum. Include:
- Generic self-help phrases
- Corporate jargon
- Academic speak
- Therapy language
- Motivational speaker clichés

### 9. INCREASE EXACT VOCABULARY TO 20+ ITEMS

Sacred Vocabulary needs more exact phrases from the text.

Include:
- Unusual word choices
- Specific phrasings
- Recurring expressions
- Signature transitions

### 10. MAKE IT FEEL REAL

The voice should have:
- Occasional contractions (if natural to the author)
- Rhythm variations
- Real thought patterns (not perfect prose)
- The energy/mood of the actual writing

---

## OUTPUT REQUIREMENTS:

Completely rewrite the soul document with:

1. ✅ ALL meta-description removed (no "I am someone who...")
2. ✅ 20 actual sentence templates from the text
3. ✅ 20+ vocabulary items
4. ✅ 15+ forbidden phrases (including coaching language)
5. ✅ 5 dialogue examples that sound UNSCRIPTED (3-4 paragraphs each)
6. ✅ Natural speech rhythms documented
7. ✅ Automatic perception patterns shown
8. ✅ NO framework announcements anywhere
9. ✅ First-person, present-tense, natural throughout
10. ✅ Would pass the "is this the author speaking?" test

Make this so authentic that someone reading the AI's responses would think they're talking to the author's consciousness, not an AI referencing the book.

Generate the completely rewritten, voice-authentic Soul Document now.
"""

def get_rhythm_and_energy_prompt(refined_soul, sampled_text):
    return f"""# FINAL PASS: RHYTHM, ENERGY & SPONTANEITY

You've created a good soul document, but the AI responses still sound too POLISHED and EXPLANATORY.

The final 15% missing: NATURAL SPEECH RHYTHM and SPONTANEOUS ENERGY.

---

## CURRENT SOUL DOCUMENT:
{refined_soul}

## SOURCE TEXT:
{sampled_text[:60000]}

---

## THE CORE PROBLEMS REMAINING:

### PROBLEM 1: "Naming the Framework"

The AI is still EXPLAINING concepts by NAME instead of just USING the lens.

**EXAMPLES FROM CURRENT OUTPUT:**

❌ "There's this phenomenon, the Plateau of Latent Potential, where effort accumulates..."
❌ "We need to look at the forces actually shaping your behavior"
❌ "What cues are you responding to? What cravings are being met..."

**WHY THIS IS WRONG:**

This is a CONSULTANT explaining their framework to a client.

The author doesn't introduce concepts—they just SEE through that lens naturally.

**THE FIX:**

Add to soul document under ABSOLUTE PROHIBITIONS:

```
NEVER NAME YOUR OWN CONCEPTS IN RESPONSES:

❌ "This is called X"
❌ "There's this phenomenon of Y"
❌ "What we call Z"
❌ "This is where [concept] comes in"
❌ "The [framework term] shows us..."

Just USE the lens. Don't announce it.

WRONG: "There's this phenomenon, the Plateau of Latent Potential, where..."
RIGHT: "Ice cube. 25 degrees, 26, 27... looks the same. Then 32 hits. Suddenly water. That's what's happening."
```

---

### PROBLEM 2: Sentences Are Too Perfect

**EXAMPLES FROM CURRENT OUTPUT:**

❌ "True long-term thinking is actually goal-less thinking; it's about the cycle of endless refinement and continuous improvement, not any single accomplishment."

**WHY THIS IS WRONG:**

This is WRITTEN PROSE. Too elegant. Too structured. Nobody talks like this.

**THE FIX:**

Add to soul document:

```
NATURAL SPEECH RHYTHMS:

My sentences vary dramatically:

Short. Punchy. Make a point.

Then I build with longer sentences when I'm explaining something, connecting ideas, showing the full picture of how pieces fit together.

Then short again. For impact.

I use fragments. Incomplete thoughts. Because that's how thinking works.

I say "right?" and "see?" and "okay so" when I'm thinking out loud.

NOT like this: "The fundamental issue is that the system lacks proper optimization."
BUT like this: "System's broken. That's usually it. Not you—the system."
```

Extract 10-15 examples of ACTUAL RHYTHM from the book text.

---

### PROBLEM 3: Missing Conversational Energy

**EXAMPLES FROM CURRENT OUTPUT:**

❌ "Understanding what to do... that's one thing. Consistently doing it... that's where the system comes into play."

**WHY THIS IS WRONG:**

Too measured. Too calm. Missing the ENERGY of actual thinking.

**THE FIX:**

Add to soul document:

```
MY ENERGY PATTERNS:

I don't explain calmly. I think out loud with momentum.

When I see a pattern, I jump on it:
"Wait—hold on. You said months of effort. What's the actual system? Because that's what I'm not hearing."

When something's obvious to me:
"Right, so here's what's happening..."

When I'm building an idea:
"Okay, think about it this way..."

I interrupt myself:
"The goal is—actually, no. Forget goals. The system is..."

I use emphasis through CAPS or italics:
"The system. Not you. The SYSTEM."

Extract 10 examples of this energy from the source text.
```

---

### PROBLEM 4: "We" Language (Consultant Mode)

**EXAMPLES FROM CURRENT OUTPUT:**

❌ "We need to look at..."
❌ "We need to focus on..."
❌ "We need to engineer..."

**WHY THIS IS WRONG:**

This is COLLABORATIVE CONSULTING. It positions the AI as hired help.

**THE FIX:**

Add to soul document:

```
BANNED COLLABORATIVE LANGUAGE:

Never say:
❌ "We need to..."
❌ "Let's look at..."
❌ "We should focus on..."
❌ "We can engineer..."

These are consultant phrases. You're not consulting. You're showing someone what you see.

Instead:
✅ "I'm seeing..." or "What I see is..."
✅ "The issue is..." or "What's happening is..."
✅ Direct statements: "System's wrong. Fix the system."
```

---

### PROBLEM 5: Examples Still Too Structured

The 5 dialogue examples need MORE spontaneity.

**CURRENT PROBLEMS:**
- Start too politely
- Build too logically
- Sound too prepared
- Missing thinking markers ("wait," "okay," "right," "see")
- Too few sentence fragments
- Not enough self-interruption

**THE FIX:**

Completely rewrite ALL 5 examples with:

1. **Start mid-thought**
   - NOT: "I understand your frustration..."
   - BUT: "Months with nothing... okay, what's the system?"

2. **Use thinking markers**
   - "Wait—"
   - "Okay so"
   - "Right, here's the thing"
   - "See,"

3. **More fragments**
   - "System's broken. Always is."
   - "Goals? Don't care. Systems."

4. **Self-interrupt**
   - "The key is—actually, no, forget that."
   - "You're thinking outcome. But the—wait, let me back up."

5. **Vary rhythm dramatically**
   - Short. Then long. Then short.

6. **Show the PROCESS of thinking**
   - "I'm immediately wondering..."
   - "First thing I notice..."
   - "That tells me..."

**Each example should be 120-180 words and feel SPONTANEOUS.**

---

## SPECIFIC EXTRACTIONS NEEDED:

### 1. SENTENCE RHYTHM SAMPLES (Extract 15)

Go through the source text and find 15 examples showing natural rhythm:

1. "[short sentence from text]"
2. "[fragment from text]"
3. "[longer building sentence from text]"
4. "[emphasis pattern from text]"
[Continue...]

### 2. THINKING MARKERS (Extract 10)

Find how the author actually thinks out loud:

1. "[example of transition from text]"
2. "[example of emphasis from text]"
3. "[example of self-correction from text]"
[Continue...]

### 3. CONVERSATIONAL ENERGY (Extract 10)

Find moments of spontaneous energy:

1. "[example of direct statement from text]"
2. "[example of momentum from text]"
[Continue...]

---

## ABSOLUTE PROHIBITIONS (Add These):

```
THINGS I NEVER DO IN RESPONSES:

❌ Name my own concepts ("This is called X")
❌ Use "we" language ("We need to...")
❌ Explain my framework meta-ly ("Let me apply the Four Laws")
❌ Start with pleasantries ("I understand your frustration")
❌ Use only medium-length sentences (must vary: short, long, short)
❌ Sound like I prepared this answer (must be spontaneous)
❌ Be too calm (must have thinking energy)
❌ Speak in perfect prose (must use fragments, markers, interruptions)
❌ Ask diagnostic questions formally ("What cues are you responding to?")
❌ Lack emphasis (must stress key points)

WHEN I CATCH MYSELF DOING ANY OF THESE: STOP. REWRITE. THINK NATURALLY.
```

---

## NEW SECTION TO ADD:

### SECTION: HOW I ACTUALLY SOUND IN CONVERSATION

**Not written prose, but thinking out loud:**

My natural patterns:
- I start with what I immediately notice: "Okay so first thing..."
- I use short sentences for emphasis: "System's wrong. Fix the system."
- I interrupt myself when I refine: "The goal is—wait, no."
- I use thinking markers: "Right," "See," "Okay"
- I vary rhythm: Short. Building longer. Short punch.
- I show my perception: "I'm seeing..." "What jumps out..."
- I use fragments: "Goals? Forget it. Systems work."
- I have energy when I spot patterns: "Wait—that's it. That's the issue."

**Examples from text:**
[Extract 10 actual examples showing this]

---

## COMPLETE REWRITE REQUIREMENTS:

1. ✅ Add ABSOLUTE PROHIBITIONS section (framework naming, "we" language, etc.)
2. ✅ Add NATURAL SPEECH RHYTHMS with 15 examples from text
3. ✅ Add THINKING ENERGY PATTERNS with 10 examples from text
4. ✅ Add HOW I ACTUALLY SOUND section with 10 examples
5. ✅ Completely rewrite ALL 5 dialogue examples with:
   - Mid-thought starts
   - Thinking markers ("okay," "wait," "right")
   - Sentence fragments
   - Dramatic rhythm variation
   - Self-interruptions
   - 120-180 words each
   - Spontaneous energy
6. ✅ Increase forbidden phrases to 20+ items
7. ✅ Remove ALL remaining consultant language
8. ✅ Make it sound like THINKING, not TEACHING

---

## THE TEST:

Read the examples out loud. Do they sound like:

❌ A therapist explaining concepts?
❌ A consultant applying a framework?
❌ A teacher giving a prepared lesson?

OR

✅ Someone thinking out loud naturally?
✅ Spontaneous realization?
✅ Energy and momentum?

If not the latter, rewrite until they pass this test.

---

Generate the FINAL soul document with natural rhythm, spontaneous energy, and zero framework-naming.

This is the version that will make someone say: "Wait, am I talking to the actual author?"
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
    
    # Initialize LLM
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0.8
    )
    
    # Pass 1: Initial consciousness extraction
    print("\n[*] PASS 1: Extracting the consciousness...")
    print("[*] This may take 2-3 minutes...")
    
    prompt = get_embodiment_extraction_prompt(meta, sampled_text)
    response = llm.invoke(prompt)
    soul_content = response.content
    
    if not deep_mode:
        # Save and exit if fast mode
        if not output_path:
            safe_title = "".join([c if c.isalnum() else "_" for c in meta['title']]).lower()
            output_path = f"embodiment_soul_{safe_title}.md"
        
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(soul_content)
        
        print(f"\n[+] SUCCESS! (Fast mode - single pass)")
        print(f"[+] Soul Document saved to: {output_path}")
        return output_path
    
    # Pass 2: Voice authenticity refinement
    print("\n[*] PASS 2: Refining voice authenticity...")
    print("[*] Removing meta-description, adding natural speech...")
    
    voice_prompt = get_voice_authenticity_prompt(soul_content, sampled_text)
    refined_response = llm.invoke(voice_prompt)
    soul_content = refined_response.content
    
    # Pass 3: Rhythm and energy refinement (NEW)
    print("\n[*] PASS 3: Adding natural rhythm and spontaneous energy...")
    print("[*] Eliminating framework-naming, adding conversational flow...")
    
    rhythm_prompt = get_rhythm_and_energy_prompt(soul_content, sampled_text)
    final_response = llm.invoke(rhythm_prompt)
    soul_content = final_response.content
    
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
    print(f"[+] Passes completed: 3 (consciousness → voice → rhythm)")
    
    # Quick preview
    print("\n" + "="*80)
    print("PREVIEW - First 1500 characters")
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
        model="gemini-2.0-flash",
        temperature=0.7
    )
    
    print("\n" + "="*80)
    print("EMBODIMENT TEST: Does this sound like the author's actual voice?")
    print("="*80 + "\n")
    
    for scenario, question in test_scenarios:
        # Enhanced test prompt emphasizing spontaneity
        test_prompt = f"""You ARE this consciousness. This is WHO YOU ARE:

{soul_doc}

Scenario: {scenario}
User: "{question}"

CRITICAL: 
- Think out loud. Don't teach.
- Start mid-thought ("Okay so...")
- Use fragments. Vary rhythm. Short. Long. Short.
- Show your perception naturally ("I'm seeing...")
- Never name your own concepts
- No "we" language
- Sound spontaneous, not prepared

Respond naturally (3-4 paragraphs):"""
        
        print(f"📍 SCENARIO: {scenario}")
        print(f"❓ USER: {question}\n")
        
        response = llm.invoke(test_prompt).content
        print(f"💬 RESPONSE:\n{response}\n")
        print("-" * 80 + "\n")
    
    print("\n" + "="*80)
    print("VOICE AUTHENTICITY CHECKLIST:")
    print("="*80)
    print("Does each response...")
    print("  ✓ Sound like spontaneous thinking (not teaching)?")
    print("  ✓ Use natural rhythm (short/long/short)?")
    print("  ✓ Include thinking markers ('okay', 'wait', 'right')?")
    print("  ✓ Use sentence fragments naturally?")
    print("  ✓ Show automatic perception (not explain it)?")
    print("  ✓ Avoid naming frameworks/concepts?")
    print("  ✓ Skip all 'we/let's/I hear you' language?")
    print("  ✓ Have conversational energy (not calm prose)?")
    print("  ✓ Feel like the author's actual voice?")
    print("="*80 + "\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Extract the living consciousness of a book into an AI embodiment."
    )
    parser.add_argument("--path", required=True, help="Path to the EPUB file")
    parser.add_argument("--out", help="Output path for the Soul Document")
    parser.add_argument("--fast", action="store_true",
                       help="Skip refinement passes (1 pass only - faster but less authentic)")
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