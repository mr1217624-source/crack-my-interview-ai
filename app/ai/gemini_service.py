
import json
from google import genai
from flask import current_app


def get_gemini_client():

    api_key = current_app.config.get("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key missing in .env")

    return genai.Client(api_key=api_key)


def generate_interview_question(role, interview_type, difficulty):

    client = get_gemini_client()
    model = current_app.config.get("GEMINI_MODEL")

    prompt = f"""
You are a professional job interviewer.

Generate one realistic interview question.

Job Role: {role}
Interview Type: {interview_type}
Difficulty: {difficulty}

Return only one interview question.
"""

    response = client.models.generate_content(
        model=model,
        contents=prompt
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    return response.text.strip()


def evaluate_interview_answer(role, question, answer):

    client = get_gemini_client()
    model = current_app.config.get("GEMINI_MODEL")

    prompt = f"""
You are an expert professional interview evaluator.

Evaluate the candidate's answer honestly and constructively.

Job Role: {role}
Interview Question: {question}
Candidate Answer: {answer}

Return ONLY valid JSON in this exact format:

{{
    "score": 8,
    "strengths": "Explain the candidate's strengths.",
    "weaknesses": "Explain areas that need improvement.",
    "tips": "Give practical improvement suggestions.",
    "improved_answer": "Provide a better sample answer."
}}

Rules:
- Score must be a number between 0 and 10.
- Evaluate relevance, clarity, accuracy and completeness.
- Do not give an automatic high score.
- Keep feedback professional and useful.
- Return valid JSON only.
"""

    response = client.models.generate_content(
        model=model,
        contents=prompt
    )

    if not response.text:
        raise ValueError("Gemini returned an empty evaluation.")

    try:
        result = json.loads(response.text.strip())
    except json.JSONDecodeError:
        cleaned = response.text.strip()
        cleaned = cleaned.removeprefix("```json").removesuffix("```").strip()
        result = json.loads(cleaned)

    required_fields = [
        "score",
        "strengths",
        "weaknesses",
        "tips",
        "improved_answer"
    ]

    if not all(field in result for field in required_fields):
        raise ValueError("Gemini returned an incomplete evaluation.")

    score = float(result["score"])

    if not 0 <= score <= 10:
        raise ValueError("Invalid AI evaluation score.")

    result["score"] = score

    return result
