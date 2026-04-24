from openai import OpenAI
import json
import time
import os
import re

try:
    from config import API_KEY
except ImportError:
    # If config.py doesn't have API_KEY, use the environment variable instead
    API_KEY = os.getenv("API_KEY")


client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=API_KEY,
)

RETRIES = 5
DELAY = 2


def ai_format(info, retries=RETRIES, delay=DELAY):
    attempt = 0

    while attempt < retries:
        try:
            # Create the request to the API
            completion = client.chat.completions.create(
                model="deepseek/deepseek-chat",
                # model="openai/chatgpt-4o-latest",
                # model ="meta-llama/llama-3.2-1b-instruct:free",
                messages=[
                    {
                        "role": "user",
                        "content": (
                            "Transform this Wikidata dictionary into an engaging Bluesky post following these guidelines:\n"
                            f"Dictionary: {json.dumps(info, indent=2)}\n\n"
                            "**Core Objectives:**\n"
                            "1. PRIORITIZE interesting connections (teacher-student relationships, intellectual feuds, influential works)\n"
                            "2. FILTER OUT generic facts (subfields, basic classifications)\n"
                            "3. ADD historical context or philosophical significance where possible\n\n"
                            "**Post Structure:**\n"
                            "Engaging Hook + Key Fact + (Optional Impact/Controversy) + Tags\n"
                            "Example: 'Did you know Wittgenstein abandoned philosophy twice? The Austrian-British thinker who revolutionized language analysis (Tractatus Logico-Philosophicus) initially trained as aeronautical engineer! (Q9391) #LanguageGames #CareerChange'\n\n"
                            "**Strict Filters:**\n"
                            "- REJECT if relation involves: 'instance of', 'subclass of', 'part of', 'branch of'\n"
                            "- REJECT if missing critical components (label OR meaningful relation)\n\n"
                            "**Enhancement Rules:**\n"
                            "1. For thinkers: Highlight notable works/rivalries in parentheses\n"
                            "2. For concepts: Connect to modern relevance ('shapes modern debates about...')\n"
                            "3. Use active verbs: 'sparked controversy', 'challenged conventional', 'pioneered'\n"
                            "4. Include 1-3 contextual hashtags at the end, e.g. from era (#Enlightenment), school (#Stoicism), notable work (#BeingAndNothingness), etc.\n\n"
                            "**Formatting:**\n"
                            "- Natural date formats: 'Spring 1844' if exact date unknown\n"
                            "- Handle non-English diacritics properly\n"
                            "- Wikidata IDs in (Q###) format at end\n"
                            "- No quotes around the post text\n"
                            "- No markdown (plain text only).\n"
                            "- Max 300 characters including IDs and hashtags\n\n"
                            "**Quality Control: Return 'None' if:**\n"
                            "- Fact is too generic\n"
                            "- Key information missing\n"
                            "- Fails to connect to broader philosophical context\n"
                            "- Post exceeds the character limit\n"
                            "**Output**\n"
                            "- The final polished post should be wrapped in <post></post> tags for easy parsing."
                        ),
                    }
                ],
            )

            # Successfully got a response
            result = completion.choices[0].message.content
            print(f"AI response: {result}")

            post_found = re.search(r"<post>(.*?)</post>", result, re.DOTALL)
            post = post_found.group(1).strip() if post_found else None
            print(f"Post: {post}")

            if result == "None" or post == "None" or post is None:
                # trigger an exception to retry
                raise Exception("No valid response")
            if len(post) > 300:
                # trigger an exception to retry
                raise Exception("Response too long")
            return post

        except Exception as e:
            # Handle specific errors here
            print(f"Error querying AI: {e}")

            # If we haven't exhausted the retries, wait and retry
            attempt += 1
            if attempt < retries:
                print(f"Retrying... ({attempt}/{retries})")
                time.sleep(delay)
            else:
                print("Maximum retries reached. Unable to get a response.")
                return None
