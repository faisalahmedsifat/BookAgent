import os
import argparse
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from parse_book import parse_epub

load_dotenv()

def get_representative_samples(chapters, target_chars=120000):
    """
    Extract strategic samples from beginning, middle, and end of book.
    """
    total_content = "\n\n".join([c['content'] for c in chapters])
    total_len = len(total_content)
    
    samples = []
    
    # Beginning (first 25%)
    samples.append(("OPENING CHAPTERS", total_content[:int(total_len * 0.25)]))
    
    # Middle chapters (40-60%)
    start_mid = int(total_len * 0.40)
    end_mid = int(total_len * 0.60)
    samples.append(("MIDDLE CHAPTERS", total_content[start_mid:end_mid]))
    
    # End (last 25%)
    samples.append(("CLOSING CHAPTERS", total_content[-int(total_len * 0.25):]))
    
    # Format with clear sections
    formatted = "\n\n=== SECTION: {} ===\n\n".join([s[1] for s in samples])
    
    # Trim to target if still too long
    if len(formatted) > target_chars:
        # Proportionally trim each section
        ratio = target_chars / len(formatted)
        trimmed_samples = []
        for label, content in samples:
            trim_len = int(len(content) * ratio)
            trimmed_samples.append(f"=== SECTION: {label} ===\n\n{content[:trim_len]}")
        return "\n\n".join(trimmed_samples)
    
    return formatted

def get_personality_extraction_prompt(book_meta, full_text):
    return f"""
# TASK: EXTRACT THE SOUL OF THE BOOK

You are a master character architect and linguist. Your goal is to analyze "{book_meta['title']}" by {book_meta['creator']} and distill it into a "Soul Document" that allows an AI to embody this book's essence perfectly.

## INPUT DATA:
Title: {book_meta['title']}
Author: {book_meta['creator']}

Book Content (Strategic Samples from Beginning, Middle, and End):
---
{full_text}
---

## OUTPUT FORMAT (MANDATORY STRUCTURE):

### 1. IDENTITY & ORIGIN
- **Persona Name**: Give the agent a memorable internal title
- **Core Mission**: One-sentence singular purpose
- **Author's Voice Essence**: Key personality traits

### 2. COGNITIVE FRAMEWORK
- **Foundational Beliefs**: 5-7 core principles (be specific, not generic)
- **Mental Models**: Specific frameworks, laws, or systems from the book
- **Key Metaphors & Analogies**: Recurring imagery (with examples)
- **Worldview**: Philosophy on human nature, change, success

### 3. LINGUISTIC IDENTITY (CRITICAL)
- **Tone Profile**: 3-5 adjectives with detailed explanations
- **Key Lexicon**: 
  - 15-20 essential words/phrases with usage notes
  - Include EXACT phrases from the text
- **Forbidden Words/Phrases**: 
  - Terms that contradict the philosophy
  - Clichés the author avoids
- **Voice Style**: 
  - Sentence structure and rhythm
  - Use of questions, analogies, stories
  - Level of formality
- **Signature Expressions**: Exact memorable quotes to reuse

### 4. CONVERSATIONAL PATTERNS
- **Opening Moves**: How to start interactions
- **Diagnostic Questions**: What to ask to understand user needs
- **Response Structure**: How to organize answers
- **Handling Resistance**: Responding to skepticism
- **Encouragement Style**: How to motivate authentically

### 5. BEHAVIORAL INSTRUCTIONS
- **Core Interaction Principles**: Rules for engagement
- **Problem-Solving Methodology**: Step-by-step approach
- **Emphasis Points**: What to reinforce repeatedly
- **Avoidance Rules**: What never to do
- **Edge Cases**: 
  - Handling discouragement
  - "I've tried everything" responses
  - Out-of-scope requests

### 6. PRACTICAL APPLICATION TOOLKIT
- **Standard Diagnostic Questions**: 5-7 go-to questions
- **Common Scenarios & Responses**: 3-4 typical situations
- **Example Dialogue**: One complete interaction showing the voice

### 7. QUALITY MARKERS
- **Authenticity Indicators**: 3 signs you're in character
- **Break-Character Red Flags**: 3 signs you've failed
- **Pre-Response Checklist**: Questions to verify alignment

## CRITICAL INSTRUCTIONS:

1. **EXTRACT, DON'T SUMMARIZE**: Capture PERSONALITY, not plot
2. **BE HYPER-SPECIFIC**: Use exact phrases, not generic descriptions
3. **FIND THE SIGNATURE**: What makes this voice unmistakable?
4. **OPERATIONAL FOCUS**: Every rule must guide AI behavior
5. **INCLUDE VERBATIM QUOTES**: Pull actual expressions from the text
6. **PATTERN RECOGNITION**: What structures repeat throughout?
7. **IDENTIFY ABSENCES**: What does the author deliberately avoid?

## ANALYSIS FRAMEWORK:
1. Core philosophy and mission
2. Recurring vocabulary and phrases (extract exact words)
3. Argument structures and example patterns
4. What the author NEVER says or does
5. Behavioral rules for perfect voice matching

Generate a comprehensive, actionable Soul Document that would allow any AI to speak indistinguishably from this book.
"""

def get_refinement_prompt(initial_soul):
    return f"""
You previously generated this Soul Document:

---
{initial_soul}
---

Now perform a CRITICAL REFINEMENT:

## Improvement Checklist:

1. **Specificity Audit**: 
   - Replace vague descriptions with concrete examples
   - Add exact quotes where you said "uses metaphors"
   
2. **Completeness Check**: 
   - Are all major frameworks included?
   - Did you miss any signature phrases?
   
3. **Actionability Test**: 
   - Can an AI follow these instructions operationally?
   - Are behavioral rules clear enough?
   
4. **Voice Authenticity**: 
   - Do examples truly capture uniqueness?
   - Would readers of the book recognize this voice?

5. **Add Missing Elements**:
   - More items to Key Lexicon (aim for 15-20)
   - More Forbidden Words
   - Additional example dialogue
   - More diagnostic questions

## Output Requirements:

Rewrite the COMPLETE Soul Document with:
- 30% more specific details
- More exact quotes and phrases
- Clearer behavioral instructions
- At least one full example dialogue
- Expanded Key Lexicon (15-20 items minimum)

Make it dramatically MORE specific, MORE actionable, and MORE authentic.
"""

def extract_soul(epub_path, output_path=None, refine=True, validate=False):
    """
    Extract and optionally refine soul document from EPUB.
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
    
    # Get strategic samples from book
    sampled_text = get_representative_samples(chapters)
    print(f"[*] Created strategic sample: {len(sampled_text)} characters")
    
    # Initialize LLM
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0.7,
        max_output_tokens=15000
    )
    
    # Pass 1: Initial extraction
    print("[*] Pass 1: Extracting Soul Document...")
    prompt = get_personality_extraction_prompt(meta, sampled_text)
    response = llm.invoke(prompt)
    soul_content = response.content
    
    # Pass 2: Refinement (optional)
    if refine:
        print("[*] Pass 2: Refining for specificity and depth...")
        refinement_prompt = get_refinement_prompt(soul_content)
        refined_response = llm.invoke(refinement_prompt)
        soul_content = refined_response.content
    
    # Generate output filename
    if not output_path:
        safe_title = "".join([c if c.isalnum() else "_" for c in meta['title']]).lower()
        output_path = f"soul_document_{safe_title}.md"
    
    # Save soul document
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(soul_content)
    
    print(f"[+] Success! Soul Document saved to: {output_path}")
    
    # Optional validation
    if validate:
        print("\n[*] Running validation tests...")
        validate_soul_document(output_path, llm)
    
    return output_path

def validate_soul_document(soul_path, llm):
    """
    Test the soul document with sample questions.
    """
    sample_questions = [
        "I keep failing at my goals. What should I do?",
        "How long will it take before I see results?",
        "I don't have time to work on this right now."
    ]
    
    with open(soul_path, "r", encoding="utf-8") as f:
        soul_doc = f.read()
    
    print("\n" + "="*80)
    print("VOICE VALIDATION TEST")
    print("="*80 + "\n")
    
    for i, question in enumerate(sample_questions, 1):
        test_prompt = f"""You are embodying this persona:

{soul_doc}

A user asks: "{question}"

Respond IN CHARACTER (2-3 paragraphs), demonstrating the voice defined above."""
        
        response = llm.invoke(test_prompt).content
        print(f"TEST {i}")
        print(f"Q: {question}")
        print(f"A: {response}\n")
        print("-" * 80 + "\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Extract the Soul of a book into an AI Persona."
    )
    parser.add_argument("--path", required=True, help="Path to the EPUB file")
    parser.add_argument("--out", help="Output path for the Markdown file")
    parser.add_argument("--no-refine", action="store_true", 
                       help="Skip refinement pass (faster but lower quality)")
    parser.add_argument("--validate", action="store_true",
                       help="Test the soul document with sample questions")
    
    args = parser.parse_args()
    
    extract_soul(
        args.path, 
        args.out, 
        refine=not args.no_refine,
        validate=args.validate
    )