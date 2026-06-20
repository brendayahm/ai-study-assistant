import os
from datetime import datetime
from flask import Flask, render_template, request
from google import genai
from google.cloud import storage
import requests

app = Flask(__name__)

PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT")
LOCATION = os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")
BUCKET_NAME = os.environ.get("STUDY_BUCKET_NAME", "study-assistant-files-499917")
STUDY_TOOLS_URL = os.environ.get("STUDY_TOOLS_URL")

client = genai.Client(
    vertexai=True,
    project=PROJECT_ID,
    location=LOCATION,
)

storage_client = storage.Client(project=PROJECT_ID)

MODEL_NAME = "gemini-2.5-flash"


def build_prompt(user_input, mode, file_text="", tool_results=None):
    system_context = """
You are an AI Study Assistant for college students in technical courses.
Your job is to help students understand course material, prepare for exams,
generate practice questions, flashcards, and explain difficult concepts clearly.

Always be helpful, accurate, beginner-friendly, and structured.
If the student asks for code, explain the logic step-by-step.
"""

    if mode == "summary":
        task_instruction = "Summarize the study material clearly with bullet points and key takeaways."
    elif mode == "quiz":
        task_instruction = "Create a practice quiz with questions, answer choices, correct answers, and short explanations."
    elif mode == "flashcards":
        task_instruction = "Create flashcards in Q/A format from the material."
    elif mode == "explain":
        task_instruction = "Explain the topic like the student is learning it for the first time."
    elif mode == "study_plan":
        task_instruction = "Create a realistic study plan based on the student's request."
    else:
        task_instruction = "Answer the student's question clearly and helpfully."

    tool_context = ""
    if tool_results:
        tool_context = f"""
External tool results:
- Tool used: {tool_results.get("tool_used")}
- Word count: {tool_results.get("word_count")}
- Character count: {tool_results.get("character_count")}
- Estimated reading time: {tool_results.get("estimated_reading_minutes")} minutes
"""

    return f"""
{system_context}

Task:
{task_instruction}

Student input:
{user_input}

{tool_context}

Uploaded study material:
{file_text}
"""


def upload_file_to_storage(file):
    timestamp = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
    safe_filename = file.filename.replace(" ", "_")
    blob_name = f"uploads/{timestamp}-{safe_filename}"

    bucket = storage_client.bucket(BUCKET_NAME)
    blob = bucket.blob(blob_name)

    file.seek(0)
    blob.upload_from_file(file, content_type=file.content_type)

    return blob_name


def read_uploaded_file(file):
    filename = file.filename.lower()

    if filename.endswith(".txt"):
        file.seek(0)
        return file.read().decode("utf-8", errors="ignore")

    if filename.endswith(".pdf"):
        return """
A PDF was uploaded and stored in Cloud Storage.
This version records the PDF upload but does not extract PDF text yet.
For AI summarization, upload a .txt file or paste notes into the text box.
"""

    return """
An uploaded file was stored in Cloud Storage.
For AI summarization, upload a .txt file or paste notes into the text box.
"""


def call_study_tools(text):
    if not STUDY_TOOLS_URL or not text.strip():
        return None

    try:
        response = requests.post(
            STUDY_TOOLS_URL,
            json={"text": text},
            timeout=10,
        )
        response.raise_for_status()
        return response.json()
    except Exception as error:
        return {
            "tool_used": "Cloud Function study_tools",
            "word_count": "Unavailable",
            "character_count": "Unavailable",
            "estimated_reading_minutes": "Unavailable",
            "error": str(error),
        }


@app.route("/", methods=["GET", "POST"])
def index():
    response_text = ""
    uploaded_file_name = ""
    cloud_storage_path = ""
    tool_results = None

    if request.method == "POST":
        user_input = request.form.get("user_input", "")
        mode = request.form.get("mode", "general")
        uploaded_file = request.files.get("study_file")

        file_text = ""

        if uploaded_file and uploaded_file.filename:
            uploaded_file_name = uploaded_file.filename

            cloud_storage_path = upload_file_to_storage(uploaded_file)

            uploaded_file.seek(0)
            file_text = read_uploaded_file(uploaded_file)

        combined_text = f"{user_input}\n\n{file_text}".strip()
        tool_results = call_study_tools(combined_text)

        if user_input.strip() or file_text.strip():
            prompt = build_prompt(user_input, mode, file_text, tool_results)

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
            )

            response_text = response.text

    return render_template(
        "index.html",
        response=response_text,
        uploaded_file_name=uploaded_file_name,
        cloud_storage_path=cloud_storage_path,
        bucket_name=BUCKET_NAME,
        tool_results=tool_results,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)