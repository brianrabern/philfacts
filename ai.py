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
                # model="google/gemini-2.0-flash-exp:free",
                model = "gpt-3.5-turbo",
                messages=[
                    {
                        "role": "user",
                        "content": (
                            "Using the following dictionary, create a polished and engaging Bluesky post in the form: "
                            "\"Did you know that {label}, {description}, {relation_name} {object}?\" (wikidata) "
                            "For example: \"Did you know that Ludwig Wittgenstein, an Austrian-British philosopher, was a student of Bertrand Russell? (Q9391, P184)\" "
                            "Follow these guidelines: "
                            "(i) Format dates in a human-readable way (e.g., 'October 31, 1930'). "
                            "(ii) Escape special characters and handle non-English characters properly. "
                            "(iii) Use human-readable phrasing for the relation name. "
                            "(iv) Choose the correct verb form for the relation (e.g., 'was born in,' 'wrote'). "
                            "(v) Use the correct pronouns (e.g., 'he,' 'she') and articles ('a,' 'an'). "
                            "(vi) Ensure proper punctuation, capitalization, and pluralization. "
                            "(vii) Add relevant hashtags for context. "
                            "If the relation and object are missing, base the post only on the label and description. "
							"In this case the post form will be more like \"Did you know that {label} is/was {description}?\""
                            "The post should be accurate, concise, and engaging without straying from the facts.\n\n"
                            f"{json.dumps(info, indent=2)}"
                            "If you think the fact is not at all interesting or the info coming in is insufficient, return the string 'None'."
							"Finally, take a deep breath and read the sentence again to ensure it makes sense."
                            "Be sure to include the wikidata IDs for the entity and relation in the post."
							"Return the polished Bluesky post, and only the post, as the final output."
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
