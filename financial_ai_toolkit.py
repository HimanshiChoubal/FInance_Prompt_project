import json
from openai import OpenAI
from typing import Dict, Any

# --- 1. CONFIGURATION: PASTE YOUR KEY HERE ---
# REPLACE THE PLACEHOLDER BELOW WITH YOUR ACTUAL API KEY (starting with 'sk-')
API_KEY = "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" 

if API_KEY == "sk-YOUR_SECRET_KEY_HERE":
    print("FATAL ERROR: Please paste your API key on Line 7 to run the toolkit.")
    exit()

try:
    client = OpenAI(api_key=API_KEY) 
except Exception as e:
    print(f"FATAL ERROR: Failed to initialize client. Details: {e}")
    exit()
    
MODEL_NAME = "gpt-4o-mini"


# --- 2. THE PROMPT TEMPLATE ---
# This prompt structure forces the LLM to follow the Chain-of-Thought steps 
# and return the result in a predictable JSON format.

SYSTEM_PROMPT = """
You are an expert Financial Analysis Agent. Your task is to perform an analysis and answer a question based on a provided article.
You MUST use a Chain-of-Thought (CoT) approach for all reasoning.
Your final output MUST be a single JSON object that strictly adheres to the provided schema.
"""

COT_PROMPT_TEMPLATE = """
--- CONTEXT: Financial News Article ---
{article_text}

--- ANALYSIS TASK ---
1. **Analyze:** Identify the core financial events and implications.
2. **Sentiment:** Determine the overall market sentiment (Positive, Negative, or Neutral).
3. **Answer:** Address the specific question provided by the user, using only the article context.

--- USER QUESTION ---
{user_question}

--- REQUIRED JSON SCHEMA ---
{{
    "article_summary": "A concise summary of the article's core financial event.",
    "sentiment_analysis": {{
        "reasoning": "CoT: Step-by-step analysis of the market implication.",
        "final_sentiment": "Positive" | "Negative" | "Neutral"
    }},
    "user_q_and_a": {{
        "final_answer": "The concise answer to the user's question, based on the article."
    }}
}}

--- ANALYSIS OUTPUT (JSON Only) ---
"""

# --- 3. CORE PROCESSING AND UI ---

def analyze_financial_data(article_text: str, user_question: str) -> Dict[str, Any]:
    user_message = COT_PROMPT_TEMPLATE.format(
        article_text=article_text,
        user_question=user_question
    )
    
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message}
            ],
            response_format={"type": "json_object"}
        )
        return json.loads(response.choices[0].message.content)

    except Exception as e:
        return {"error": f"API Request Failed: {e}"}


def run_toolkit():
    print("="*70)
    print("WELCOME TO THE PROMPT-OPTIMIZED FINANCIAL AI TOOLKIT")
    print("="*70)

    # 1. Get Article Input
    print("\nSTEP 1: Paste the Financial Article/News Snippet (End with a blank line):")
    article_lines = []
    print(">>>")
    while True:
        try:
            line = input()
            if not line.strip():
                break
            article_lines.append(line)
        except EOFError: 
            break
            
    article_text = " ".join(article_lines).strip()
    
    if not article_text:
        print("\n[Exiting] No article provided.")
        return

    # 2. Get User Question
    print("\nSTEP 2: Ask a Specific Question about the Article:")
    user_question = input(">>> ").strip() or "What is the primary factor driving the current sentiment?"
    
    print("\n[PROCESSING] Running CoT analysis via LLM API...")
    
    # 3. Run Analysis
    analysis_result = analyze_financial_data(article_text, user_question)
    
    # 4. Display Results
    if 'error' in analysis_result:
        print(f"\n❌ ANALYSIS FAILED: {analysis_result['error']}")
    else:
        print("\n" + "="*70)
        print("🤖 STRUCTURED ANALYSIS REPORT")
        print("="*70)
        print(f"[SUMMARY] {analysis_result.get('article_summary', 'N/A')}")
        
        sentiment = analysis_result.get('sentiment_analysis', {})
        print("\n--- SENTIMENT CLASSIFICATION ---")
        print(f"SENTIMENT: {sentiment.get('final_sentiment', 'Unknown').upper()}")
        print("REASONING:")
        print(f"  {sentiment.get('reasoning', 'N/A')}")

        qa_block = analysis_result.get('user_q_and_a', {})
        print("\n--- USER Q&A ---")
        print(f"QUESTION: {qa_block.get('question', user_question)}")
        print("ANSWER:")
        print(f"  > {qa_block.get('final_answer', 'N/A')}")
        
        print("\n" + "="*70)
        print("Project Success: CoT logic and JSON structure enforced.")
        print("="*70)

if __name__ == "__main__":
    run_toolkit()