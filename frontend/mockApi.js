const QUESTIONS = [
  { id: "full_name", text: "What is your full name?" },
  { id: "city", text: "Which city are you applying in?" },
  { id: "study_change_flag", text: "Did you change your study program?" },
  { id: "blocked_account_ok", text: "Is your blocked account proof ready?" },
];

function isAnswered(value) {
  return value !== undefined && value !== null && value !== "";
}

function buildWarning(answers) {
  if (answers.study_change_flag === true) {
    return "You changed your study program. Your case may need extra review, so a human should check your answers.";
  }
  if (answers.blocked_account_ok === false) {
    return "Your blocked account proof is not ready. The result is less reliable until you can show that proof.";
  }
  return null;
}

export async function mockNextStep(sessionId, currentAnswers) {
  const answers = currentAnswers || {};
  const nextQuestion = QUESTIONS.find((question) => !isAnswered(answers[question.id])) || null;
  const warningMessage = buildWarning(answers);

  return {
    next_question: nextQuestion,
    is_complete: nextQuestion === null,
    confidence_warning: warningMessage !== null,
    warning_message: warningMessage,
    download_url: nextQuestion === null ? "sample.pdf" : null,
  };
}
