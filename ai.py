from openai import OpenAI
import json
import time
import os

try:
    from config import API_KEY
except ImportError:
    # If config.py doesn't have API_KEY, use the environment variable instead
    API_KEY = os.getenv("API_KEY")


client = OpenAI(
  base_url="https://openrouter.ai/api/v1",
  api_key=API_KEY,
)

RETRIES = 3
DELAY = 2

def ai_format(info, retries=RETRIES, delay=DELAY):
    attempt = 0

    while attempt < retries:
        try:
            # Create the request to the API
            completion = client.chat.completions.create(
                # model = "gpt-3.5-turbo",
                # model ="google/gemini-2.0-flash-exp:free",
                model ="meta-llama/llama-3.2-1b-instruct:free",
                messages=[
                    {
                        "role": "user",
                        "content": (
                            "Using the following dictionary, create a polished and engaging Bluesky post in the form: "
                            "\"Did you know that {label}, {description}, {relation_name} {object}?\" (wikidata) "
                            f"{json.dumps(info, indent=2)}"
                            "For example: \"Did you know that Ludwig Wittgenstein, an Austrian-British philosopher, was a student of Bertrand Russell? (Q9391, P184)\" "
                            "Follow these guidelines: "
                            "(1) Format dates in a human-readable way (e.g., 'October 31, 1930'). "
                            "(2) Escape special characters and handle non-English characters properly. "
                            "(3) Use human-readable phrasing for the relation name. "
                            "(4) Choose the correct verb form for the relation (e.g., 'was born in,' 'wrote'). "
                            "(5) Use the correct pronouns (e.g., 'he,' 'she') and articles ('a,' 'an'). "
                            "(6) Ensure proper punctuation, capitalization, and pluralization. "
                            "(7) Add relevant hashtags for context. "
                            "(8) Be sure to include the wikidata IDs for the entity and relation in the post."
                            "(9) If there is no relation given base the post only on the label and description, like \"Did you know that {label} is/was {description}? (Q123)\""
                            "(10) The post should be accurate, concise, and engaging without straying from the facts."
                            "(11) If you think the fact is not at all interesting or the info coming in is insufficient, return the string 'None'."
							"(12) Take a deep breath, then read the sentence again to ensure it makes sense."
                            "(13) Return the polished Bluesky post, and only the post, as the final output."
                        )
                    }
                ]
            )

            # Successfully got a response
            result = completion.choices[0].message.content
            return result

        except Exception as e:
            # Handle specific errors here
            print(f"Error querying OpenAI: {e}")

            # If we haven't exhausted the retries, wait and retry
            attempt += 1
            if attempt < retries:
                print(f"Retrying... ({attempt}/{retries})")
                time.sleep(delay)
            else:
                print("Maximum retries reached. Unable to get a response.")
                return None
