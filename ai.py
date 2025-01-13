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
                model = "gpt-3.5-turbo",
                # model ="google/gemini-2.0-flash-exp:free",
                # model ="meta-llama/llama-3.2-1b-instruct:free",
                messages=[
                    {
                        "role": "user",
                        "content": (
                            "Using the data in the following dictionary, create a polished and engaging Bluesky post in the form: "
                            "Did you know that {label}, {description}, {relation_name} {object}? (wikidata ids) #hashags \n"
                            f"Dictionary: {json.dumps(info, indent=2)}"
                            "Example format: Did you know that Ludwig Wittgenstein, an Austrian-British philosopher, was a student of Bertrand Russell? (Q9391, P184) #logic #AnalyticPhilosophy"
                            "Follow these guidelines: \n"
                            "(1) Format dates in a human-readable way (e.g., 'October 31, 1930').\n"
                            "(2) Escape special characters and handle non-English characters properly.\n"
                            "(3) Choose the correct verb form and correct grammar.\n"
                            "(5) Use the correct pronouns (e.g., 'he,' 'she') and articles ('a,' 'an').\n"
                            "(6) Ensure proper punctuation, capitalization, and pluralization.\n"
                            "(7) Add relevant hashtags for context.\n"
                            "(8) Be sure to cite the wikidata IDs in the post.\n"
                            "(9) If there is no relation given base the post only on the label and description, like \"Did you know that {label} is/was {description}? (Q123)\""
                            "(10) The post should be accurate, concise, and engaging without straying from the Wikidata facts.\n"
                            "(11) If the post is unintelligable or completely uninteresting or somehow incomplete (e.g. the label is missing) or contains return 'None'.\n"
                            "IMPORTANT: Return the polished Bluesky post, and only the post, as the final output."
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
