
from flask import (
    Blueprint,
    render_template,
    request,
    jsonify
)

from app.ai.gemini_service import (
    generate_interview_question,
    evaluate_interview_answer
)

main = Blueprint("main", __name__)


@main.route("/")
def home():
    return render_template("index.html")


@main.route("/api/generate-question", methods=["POST"])
def generate_question():

    data = request.get_json(silent=True) or {}

    role = data.get("role", "").strip()
    interview_type = data.get("interview_type", "HR")
    difficulty = data.get("difficulty", "Beginner")

    if not role:
        return jsonify({
            "success": False,
            "error": "Please enter a job role."
        }), 400

    if len(role) > 100:
        return jsonify({
            "success": False,
            "error": "Job role is too long."
        }), 400

    if interview_type not in ["HR", "Technical", "Behavioral"]:
        return jsonify({
            "success": False,
            "error": "Invalid interview type."
        }), 400

    if difficulty not in ["Beginner", "Intermediate", "Advanced"]:
        return jsonify({
            "success": False,
            "error": "Invalid difficulty."
        }), 400

    try:
        question = generate_interview_question(
            role,
            interview_type,
            difficulty
        )

        return jsonify({
            "success": True,
            "question": question
        })

    except Exception as error:
        print("AI Question Error:", repr(error))

        return jsonify({
            "success": False,
            "error": "Unable to generate question. Check API configuration."
        }), 500


@main.route("/api/evaluate-answer", methods=["POST"])
def evaluate_answer():

    data = request.get_json(silent=True) or {}

    role = data.get("role", "").strip()
    question = data.get("question", "").strip()
    answer = data.get("answer", "").strip()

    if not role or not question or not answer:
        return jsonify({
            "success": False,
            "error": "Role, question and answer are required."
        }), 400

    if len(role) > 100 or len(question) > 2000 or len(answer) > 10000:
        return jsonify({
            "success": False,
            "error": "Input is too long."
        }), 400

    try:
        evaluation = evaluate_interview_answer(
            role,
            question,
            answer
        )

        return jsonify({
            "success": True,
            **evaluation
        })

    except Exception as error:
        print("AI Evaluation Error:", repr(error))

        return jsonify({
            "success": False,
            "error": "Unable to evaluate answer. Please try again."
        }), 500
