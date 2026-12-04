
window.generateQuestion = async function() {
    const role = document.getElementById("role").value.trim();
    const interviewType = document.getElementById("interviewType").value;
    const difficulty = document.getElementById("difficulty").value;

    const button = document.getElementById("generateBtn");
    const loading = document.getElementById("loading");
    const result = document.getElementById("result");
    const errorBox = document.getElementById("error");
    const questionText = document.getElementById("questionText");

    result.classList.add("hidden");
    errorBox.classList.add("hidden");
    document.getElementById("evaluationResult").classList.add("hidden");

    if (!role) {
        errorBox.textContent = "Please enter a job role.";
        errorBox.classList.remove("hidden");
        return;
    }

    button.disabled = true;
    loading.classList.remove("hidden");

    try {
        const response = await fetch("/api/generate-question", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                role: role,
                interview_type: interviewType,
                difficulty: difficulty
            })
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.error || "Unable to generate question.");
        }

        questionText.textContent = data.question;
        result.classList.remove("hidden");

    } catch (error) {
        console.error("AI Question Error:", error);
        errorBox.textContent = error.message;
        errorBox.classList.remove("hidden");

    } finally {
        loading.classList.add("hidden");
        button.disabled = false;
    }
};


window.evaluateAnswer = async function() {

    const role = document.getElementById("role").value.trim();
    const question = document.getElementById("questionText").textContent.trim();
    const answer = document.getElementById("answerText").value.trim();

    const button = document.getElementById("evaluateBtn");
    const loading = document.getElementById("evaluationLoading");
    const result = document.getElementById("evaluationResult");
    const errorBox = document.getElementById("evaluationError");

    result.classList.add("hidden");
    errorBox.classList.add("hidden");

    if (!question) {
        errorBox.textContent = "Please generate an interview question first.";
        errorBox.classList.remove("hidden");
        return;
    }

    if (!answer) {
        errorBox.textContent = "Please write your answer first.";
        errorBox.classList.remove("hidden");
        return;
    }

    button.disabled = true;
    loading.classList.remove("hidden");

    try {

        const response = await fetch("/api/evaluate-answer", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                role: role,
                question: question,
                answer: answer
            })
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.error || "Unable to evaluate answer.");
        }

        document.getElementById("scoreText").textContent =
            data.score + "/10";

        document.getElementById("strengthsText").textContent =
            data.strengths;

        document.getElementById("weaknessesText").textContent =
            data.weaknesses;

        document.getElementById("tipsText").textContent =
            data.tips;

        document.getElementById("improvedAnswerText").textContent =
            data.improved_answer;

        result.classList.remove("hidden");

    } catch (error) {

        console.error("AI Evaluation Error:", error);

        errorBox.textContent = error.message;
        errorBox.classList.remove("hidden");

    } finally {

        loading.classList.add("hidden");
        button.disabled = false;

    }
};
