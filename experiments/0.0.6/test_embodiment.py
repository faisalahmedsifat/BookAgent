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
    test_embodiment("soul_embodiment_doc.md")