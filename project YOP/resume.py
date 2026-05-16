from flask import Flask, render_template, request, jsonify
import PyPDF2
import re
from openai import OpenAI

client = OpenAI(api_key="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",base_url="https://openrouter.ai/api/v1")


app = Flask(__name__)

skills_list = [
    "python", "java", "c++", "html", "css",
    "javascript", "sql", "react", "flask",
    "django", "mongodb", "nodejs"
]


# Extract PDF text
def extract_text(file):
    try:
        reader = PyPDF2.PdfReader(file.stream)

        text = ""

        for page in reader.pages:
            content = page.extract_text()

            if content:
                text += content
        print(text)
        return text.lower()

    except Exception as e:
        print(e)
        return ""


# Extract skills
def extract_skills(text):

    found = []

    for skill in skills_list:

        pattern = rf"\b{re.escape(skill)}\b"

        if re.search(pattern, text):
            found.append(skill)

    return found


# ATS Score
def calculate_score(skills, text):

    score = 0

    score += len(skills) * 8

    if "project" in text:
        score += 15

    if "experience" in text:
        score += 15

    if "internship" in text:
        score += 10

    return min(score, 100)


# Chatbot
def chatbot_response(message, skills):

    try:

        response = client.chat.completions.create(

            model="openai/gpt-3.5-turbo",

            messages=[

                {
                    "role": "system",
                    "content": (
                        "You are an AI career assistant."
                    )
                },

                {
                    "role": "user",
                    "content": (
                        f"Skills: {skills}\n"
                        f"Message: {message}"
                    )
                }
            ]
        )

        return response.choices[0].message.content

    except Exception as e:

        print(e)

        return str(e)

@app.route('/')
def home():
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze():

    if 'resume' not in request.files:
        print(skills)
        print(score)
        return render_template('index.html', error="No file uploaded")

    file = request.files['resume']

    if file.filename == '':
        return render_template('index.html', error="No file selected")

    if not file.filename.lower().endswith('.pdf'):
        return render_template('index.html', error="Only PDF files allowed")

    text = extract_text(file)

    skills = extract_skills(text)

    score = calculate_score(skills, text)

    return render_template(
        'index.html',
        score=score,
        skills=skills
    )


@app.route('/chat', methods=['POST'])
def chat():

    data = request.get_json()

    message = data.get('message')
    skills = data.get('skills', [])

    response = chatbot_response(message, skills)

    return jsonify({"response": response})


if __name__ == "__main__":
    app.run(debug=True)