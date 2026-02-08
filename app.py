from flask import Flask, render_template, request
import os
import re
from typing import Optional

from google import genai
import markdown

app = Flask(__name__)

# Initialize Gemini client
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])


def extract_score(text: str) -> Optional[int]:
    """Extract score (0-10) from Gemini response."""
    patterns = [
        r"(?:score|rating)[:\s]*(\d+)(?:\s*/\s*10)?",
        r"(\d+)\s*/\s*10",
        r"(\d+)\s+out\s+of\s+10",
        r"^(\d+)(?:\s*/\s*10)?\s*[-–—]",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            score = int(match.group(1))
            if 0 <= score <= 10:
                return score
    return None


@app.route("/", methods=["GET", "POST"])
def home():
    result_html = ""
    user_prompt = ""
    score = None
    if request.method == "POST":
        user_prompt = request.form["user_prompt"]
        response = client.models.generate_content(
            model="gemini-3-flash-preview",
            contents=f"Analyze this prompt and give a score out of 10, explain the issues, and suggest a better prompt: {user_prompt}"
        )
        raw_text = response.text
        result_html = markdown.markdown(raw_text)
        score = extract_score(raw_text)

    return render_template("index.html", result=result_html, user_prompt=user_prompt, score=score)

if __name__ == "__main__":
    app.run(debug=True)