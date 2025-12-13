# chatbot.py
"""
Simple rule-based chatbot (CLI).
Reads intents from intents.json and matches user input using regex.
"""

import json
import re
import random
from pathlib import Path

INTENTS_FILE= Path("intents.json")

def load_intents(path=INTENTS_FILE):
    """Load intents JSON and return the data structure."""
    if not path.exists():
        raise FileNotFoundError(f"{path} not found.")
    with open(path, "r", encoding="utf-8") as f:
        data=json.load(f)
    return data.get("intents",[])

def normalize_text(text):
     """
    Lowercase and strip punctuation (simple normalization).
    We keep letters, numbers and spaces.
    """
     text=text.lower().strip() 
     #replace nion alphanumeric characters with spaces

     text=re.sub(r"[^a-z0-9\s]"," ",text)
     #collapse multiple spaces into one
     text=re.sub(r"\s+"," ",text)

     return text

def find_intent(user_text, intents):
    """
    Try to find the best matching intent for user_text.
    Strategy:
      1. Exact pattern match (after normalization) for any pattern in intents.
      2. Word-overlap scoring fallback: choose intent with highest overlap count.
      3. If nothing matches, return 'unknown' tag.
    """

    normalized=normalize_text(user_text)
    # 1) Exact pattern match (fast and precise)

    for intent in intents:
        for pattern in intent.get("patterns",[]):
            if normalize_text(pattern)==normalized:
                return intent
            

    # 2) Overlap scoring: count how many words match each intent's patterns
    words=set(normalized.split())
    best_intent=None
    best_score=0
    for intent in intents:
        score=0
        for pattern in intent.get("patterns",[]):
            pattern_words=set(normalize_text(pattern).split())
            score+=len(words.intersection(pattern_words))
        if score>best_score:
            best_score=score
            best_intent=intent

    if (best_score==0):
        for intent in intents:
            if intent.get("tag")=="unknown":
                return intent
            return {"tag":"unknown", "responses":["Sorry! I don't understand."]}
    return best_intent


def get_response(user_text, intents):
    """Given user text and loaded intents, return a response string."""
    intent=find_intent(user_text, intents)
    responses=intent.get("responses",[])
    if not responses:
        return "Sorry! I don't have an answer for that."
    return random.choice(responses)

def run_cli():
     """Run the chatbot in a simple command-line loop."""
     print("Chatbot (type quit  or exit to stop)\n")
     intents=load_intents()

     while True:
         user_input=input("You: ").strip()
         if user_input.lower() in ("quit","exit"):
             print("Goodbye!")
             break
         if not user_input:
             print("Bot: Please type something.")
             continue
         reply=get_response(user_input, intents)
         print(f"Bot: {reply}\n")

if __name__=="__main__":
    run_cli()

        