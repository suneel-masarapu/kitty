from asyncio import sleep
from google import genai
from dotenv import load_dotenv
from bs4 import BeautifulSoup, Comment
import json

import os

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")


def basic_html_clean(html):
    soup = BeautifulSoup(html, "html.parser")
    
    # remove script/style/noscript
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    # remove comments
    for c in soup.find_all(text=lambda t: isinstance(t, Comment)):
        c.extract()

    # extract text only
    text = soup.get_text(separator=" ")

    # compress whitespace
    text = " ".join(text.split())
    return text


client = genai.Client(api_key=api_key)

def clean_file(html_content : str) -> str :
    content = html_content
    prompt = f"""
You are a text cleaning and extraction assistant.

Task:
1. Remove ads, popups, navigation menus, sponsored links, share buttons, cookie notices, and irrelevant clutter.
2. Remove repeated section headers, sidebars, tag lists, unrelated suggestions, and comments.
3. Keep ONLY the main news content (title + body).
4. Fix grammar, punctuation, and remove unnecessary whitespace.
5. Output clean, well-written news text.

If the content indicates an error such as:
- "access denied"
- "forbidden"
- "captcha required"
- "unable to load"
- "permission denied"

Then return exactly:
access denied

Do NOT invent information. Use ONLY what is present.

Content:
{content}

Return ONLY the cleaned news text.
"""
    print(len(prompt))
    try :
        response = client.models.generate_content(
            model="gemini-flash-latest",  # <-- free-tier working model
            contents=prompt
        )
    except Exception as e :
        if "Rate limit exceeded" in str(e) :
            print("Rate limit exceeded. Sleeping for 60 seconds...")
            sleep(60)
            return clean_file(html_content)

    return response.text

if __name__ == "__main__":
    file_path = "/mnt/c/Users/sunee/OneDrive - IIT Delhi/news/date131125.json"
    with open(file_path, "r", encoding="utf-8") as file:
        file_content = json.load(file)
    #data = basic_html_clean(data)
    cleaned = []
    for data in file_content:
        #print("Cleaning:", data)
        title = data['topic']
        html = data['html']
        data = basic_html_clean(html)
        cleaned_text = clean_file(data)
        d = {
            'title': title,
            'cleaned_text': cleaned_text
        }
        cleaned.append(d)
        sleep(2)  # to avoid rate limiting
    json_file = "data/clean_data.json"
    with open(json_file, "w", encoding="utf-8") as file:
        json.dump(cleaned, file, ensure_ascii=False, indent=4)
    #print(cleaned)