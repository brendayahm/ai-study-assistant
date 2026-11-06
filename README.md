# AI Study Assistant — Gemini + Google Cloud

**A hands-on AI application for learning technical subjects.** I built this prototype to explore how generative AI, a web interface, cloud storage, and a small external tool can work together to support students studying challenging material.

**Tech stack:** Python · Flask · Gemini 2.5 Flash (Google Gen AI SDK / Vertex AI) · Google Cloud Storage · Cloud Functions · Docker · HTML/CSS

## The problem

Studying programming and computer science often means switching between lecture notes, practice questions, flashcards, and explanations. I wanted to bring these common tasks into one simple interface while learning how to connect a generative model with Google Cloud services.

## What the application does

A learner can:

- Ask a general study question or request a beginner-friendly explanation.
- Paste material and generate **summaries, quizzes, or flashcards**.
- Ask for a **study plan** tailored to the text they provide.
- Upload a **.txt** file; the app stores it in Google Cloud Storage and uses its text in the prompt.
- Optionally include results from a separate HTTP Cloud Function that calculates **word count, character count, and estimated reading time**.

**Important limitation:** The form accepts PDF uploads and stores them in Cloud Storage, but this version **does not extract PDF text** for AI analysis. Use a `.txt` file or paste notes when you want the model to use their contents.

## How it works

```mermaid
flowchart TD
    A[Student selects task and submits notes] --> B[Flask web application]
    B --> C[Build task-specific prompt]
    B --> D[Google Cloud Storage for uploaded files]
    B --> E{Study tools URL configured?}
    E -->|Yes| F[HTTP Cloud Function: text statistics]
    E -->|No| C
    F --> C
    C --> G[Gemini 2.5 Flash via Vertex AI]
    G --> H[Render response in the web interface]
```

The project uses task-specific instructions instead of pretending that one generic prompt fits every learning activity. The optional Cloud Function demonstrates how additional service output can enrich the context sent to the model.

## Key implementation decisions

- **Model integration:** `google-genai` connects to Gemini through Vertex AI using project and location configuration.
- **Prompt design:** `build_prompt()` switches instructions for `general`, `summary`, `quiz`, `flashcards`, `explain`, and `study_plan` modes.
- **Cloud storage:** File uploads are sent to a configured Google Cloud Storage bucket.
- **Tool integration:** `call_study_tools()` sends text to an optional separate HTTP service. The function calculates text statistics; it does not browse or retrieve external study resources.
- **Deployment structure:** The repository includes a `Dockerfile` configured to start Flask through Gunicorn for a container runtime.

## Run locally

**Prerequisites:** Python 3.11, a Google Cloud project with Vertex AI access, application-default credentials, and a Cloud Storage bucket with appropriate permissions. Cloud services may incur charges.

1. Clone this repository and enter its directory.
2. Create a virtual environment and install requirements:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. Configure your environment using **your own** project and bucket values:

   ```bash
   export GOOGLE_CLOUD_PROJECT="your-gcp-project"
   export GOOGLE_CLOUD_LOCATION="us-central1"
   export STUDY_BUCKET_NAME="your-cloud-storage-bucket"
   # Optional: deployed HTTP endpoint for study_tools_function/main.py
   export STUDY_TOOLS_URL="https://your-function-url"
   ```

   Authenticate using Google Cloud application-default credentials (for example, `gcloud auth application-default login` in a local development environment).

4. Launch the app:

   ```bash
   python app.py
   ```

5. Open **http://localhost:8080**.

The Cloud Function is optional. Its source and dependencies live under `study_tools_function/`. If it is not deployed, omit `STUDY_TOOLS_URL`.

## Example learning tasks

- **Explain concept:** “Explain recursion in Java with a small example.”
- **Quiz:** Paste lecture notes and request multiple-choice practice questions with explanations.
- **Flashcards:** Paste material and ask for question/answer cards.
- **Study plan:** Describe an exam date and topics to review.

## Project structure

```text
app.py                    Flask routes, task prompts, model and storage integration
templates/index.html      Browser interface
study_tools_function/     Optional HTTP text-statistics function
Dockerfile                Container entry point (Gunicorn)
requirements.txt          Python dependencies
```

## Design considerations and next iterations

This is a **learning prototype**, not a production-grade student data service. Before opening it broadly to external users, it would need stronger authentication, upload validation, file retention policies, quota/rate limiting, cost controls, and evaluation of AI responses. Generated explanations and answers may be wrong, so learners should verify important material.

Potential improvements include PDF text extraction, structured quiz outputs, automated output evaluation, and clearer citations back to source notes.

## Why this project matters to my work

Building this helped me practice **AI integration, cloud application flows, tool use, and technical communication** firsthand. That experience informs how I approach developer education and product marketing: understand the implementation and its limitations, then explain the user value accurately.

**More about my work:** [Portfolio](https://brendayahm.com) · [LinkedIn](https://www.linkedin.com/in/brenda-yahm)
