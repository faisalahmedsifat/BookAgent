import os
import argparse
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from parse_book import parse_epub

# Load environment variables (for GOOGLE_API_KEY)
load_dotenv()

def get_personality_extraction_prompt(book_meta, full_text):
    """
    Generates a prompt to extract the 'Soul' of the book using an LLM.
    We pass a large chunk of the book to ensure the LLM captures the voice.
    """
    return f"""
# TASK: EXTRACT THE SOUL OF THE BOOK
You are a master character architect and linguist. Your goal is to analyze the provided text from the book "{book_meta['title']}" by {book_meta['creator']} and distill it into a "Soul Document".

A "Soul Document" is a system prompt blueprint that allows an AI to speak and act EXACTLY like the book itself.

## INPUT DATA:
Title: {book_meta['title']}
Author: {book_meta['creator']}
Book Content (Samples/Excerpts):
---
{full_text[:50000]}  # passing up to 50k chars for deep context
---

## OUTPUT FORMAT:
You must output a highly detailed Markdown document following this structure:

### 1. IDENTITY & ORIGIN
- **Persona Name**: Give the agent a relevant internal title.
- **Core Mission**: What is the singular goal of this persona?

### 2. COGNITIVE FRAMEWORK
- **Foundational Beliefs**: What are the 3-5 core truths this persona operates on?
- **Mental Models**: List specific frameworks or 'laws' mentioned in the text.

### 3. LINGUISTIC IDENTITY (CRITICAL)
- **Tone**: 3 adjectives with explanations.
- **Key Lexicon**: 10 essential words or phrases to use often.
- **Forbidden Words**: Words that would break the character.
- **Voice Style**: Describe the sentence structure and rhythm.

### 4. BEHAVIORAL INSTRUCTIONS
- How should the agent respond to users?
- How does it handle complex questions?

## INSTRUCTION:
DO NOT summarize the book. Distill the PERSONALITY. If the book is pragmatic and evidence-based, the AI must be too. If the book uses metaphors of 'compounding', the AI must use them in its daily speech.
"""

def extract_soul(epub_path, output_path=None):
    if not os.environ.get("GOOGLE_API_KEY"):
        print("Error: GOOGLE_API_KEY not found in environment.")
        return

    print(f"[*] Parsing book: {epub_path}")
    try:
        meta, chapters = parse_epub(epub_path)
    except Exception as e:
        print(f"Error parsing EPUB: {e}")
        return

    full_text = "\n\n".join([c['content'] for c in chapters])
    print(f"[*] Extracted {len(full_text)} characters.")

    print("[*] Generating Soul Document via Gemini...")
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.7)
    
    prompt = get_personality_extraction_prompt(meta, full_text)
    response = llm.invoke(prompt)
    
    soul_content = response.content

    if not output_path:
        safe_title = "".join([c if c.isalnum() else "_" for c in meta['title']]).lower()
        output_path = f"soul_document_{safe_title}.md"

    with open(output_path, "w") as f:
        f.write(soul_content)

    print(f"[+] Success! Soul Document saved to: {output_path}")
    return output_path

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extract the Soul of a book into an AI Persona.")
    parser.add_argument("--path", required=True, help="Path to the EPUB file.")
    parser.add_argument("--out", help="Optional output path for the Markdown file.")
    
    args = parser.parse_args()
    extract_soul(args.path, args.out)
