import { nextStep as realNextStep, generatePdf } from "./api.js";
import { mockNextStep } from "./mockApi.js";

// The integrated app serves the real backend, so mock mode is off.
const USE_MOCK = false;
const TOTAL_QUESTIONS = 4;

const BOOLEAN_IDS = new Set(["study_change_flag", "blocked_account_ok"]);
const LABELS = {
  full_name: "Full name",
  city: "City",
  study_change_flag: "Changed study program",
  blocked_account_ok: "Blocked account proof ready",
};

const el = {
  startScreen: document.getElementById("start-screen"),
  questionScreen: document.getElementById("question-screen"),
  summaryScreen: document.getElementById("summary-screen"),
  startButton: document.getElementById("start-button"),
  progress: document.getElementById("progress"),
  questionText: document.getElementById("question-text"),
  textAnswer: document.getElementById("text-answer"),
  booleanAnswer: document.getElementById("boolean-answer"),
  answerInput: document.getElementById("answer-input"),
  nextButton: document.getElementById("next-button"),
  yesButton: document.getElementById("yes-button"),
  noButton: document.getElementById("no-button"),
  errorMessage: document.getElementById("error-message"),
  warningBanner: document.getElementById("warning-banner"),
  warningMessage: document.getElementById("warning-message"),
  summaryList: document.getElementById("summary-list"),
  summaryWarning: document.getElementById("summary-warning"),
  summaryWarningMessage: document.getElementById("summary-warning-message"),
  downloadButton: document.getElementById("download-button"),
  resetButton: document.getElementById("reset-button"),
  footerReset: document.getElementById("footer-reset"),
  presetClean: document.getElementById("preset-clean"),
  presetWarning: document.getElementById("preset-warning"),
};

// Demo presets: prefill all answers and go straight to the summary.
const PRESETS = {
  clean: {
    full_name: "Ada Lovelace",
    city: "Darmstadt",
    study_change_flag: false,
    blocked_account_ok: true,
  },
  warning: {
    full_name: "Grace Hopper",
    city: "Darmstadt",
    study_change_flag: true,
    blocked_account_ok: true,
  },
};

const state = {
  sessionId: null,
  answers: {},
  currentQuestion: null,
};

const client = USE_MOCK ? mockNextStep : realNextStep;

function showScreen(screen) {
  el.startScreen.classList.toggle("hidden", screen !== "start");
  el.questionScreen.classList.toggle("hidden", screen !== "question");
  el.summaryScreen.classList.toggle("hidden", screen !== "summary");
}

function setWarning(banner, messageNode, message) {
  banner.classList.toggle("hidden", !message);
  messageNode.textContent = message || "";
}

function showError(message) {
  el.errorMessage.textContent = message || "";
  el.errorMessage.classList.toggle("hidden", !message);
}

function renderQuestion(result) {
  const question = result.next_question;
  state.currentQuestion = question;

  el.questionText.textContent = question.text;

  const answeredCount = Object.keys(state.answers).length;
  el.progress.textContent = `Question ${answeredCount + 1} of ${TOTAL_QUESTIONS}`;

  const isBoolean = BOOLEAN_IDS.has(question.id);
  el.textAnswer.classList.toggle("hidden", isBoolean);
  el.booleanAnswer.classList.toggle("hidden", !isBoolean);
  el.answerInput.value = "";

  setWarning(el.warningBanner, el.warningMessage, result.confidence_warning ? result.warning_message : null);
  showError("");
  showScreen("question");
  if (!isBoolean) el.answerInput.focus();
}

function formatAnswer(id, value) {
  if (typeof value === "boolean") return value ? "Yes" : "No";
  return value;
}

function renderSummary(result) {
  el.summaryList.textContent = "";
  Object.entries(LABELS).forEach(([id, label]) => {
    const row = document.createElement("div");
    row.className = "summary-row";

    const term = document.createElement("dt");
    term.textContent = label;

    const value = document.createElement("dd");
    value.textContent = formatAnswer(id, state.answers[id]);

    row.append(term, value);
    el.summaryList.append(row);
  });

  setWarning(
    el.summaryWarning,
    el.summaryWarningMessage,
    result.confidence_warning ? result.warning_message : null,
  );

  el.downloadButton.href = result.download_url || "sample.pdf";
  showScreen("summary");
}

async function advance() {
  showError("");
  try {
    const result = await client(state.sessionId, state.answers);
    if (result.is_complete) {
      try {
        const pdf = await generatePdf(state.sessionId, state.answers);
        result.download_url = pdf.download_url;
      } catch (error) {
        showError(`Could not prepare the PDF: ${error.message}`);
      }
      renderSummary(result);
    } else {
      renderQuestion(result);
    }
  } catch (error) {
    showError(`Could not reach the service: ${error.message}`);
  }
}

function startSession() {
  state.sessionId = `session-${Date.now()}`;
  state.answers = {};
  state.currentQuestion = null;
  setWarning(el.warningBanner, el.warningMessage, null);
  advance();
}

function runPreset(answers) {
  state.sessionId = `session-${Date.now()}`;
  state.answers = { ...answers };
  state.currentQuestion = null;
  setWarning(el.warningBanner, el.warningMessage, null);
  advance();
}

function resetSession() {
  state.sessionId = null;
  state.answers = {};
  state.currentQuestion = null;
  setWarning(el.warningBanner, el.warningMessage, null);
  setWarning(el.summaryWarning, el.summaryWarningMessage, null);
  el.answerInput.value = "";
  showError("");
  showScreen("start");
}

function answerWith(value) {
  if (!state.currentQuestion) return;
  state.answers[state.currentQuestion.id] = value;
  advance();
}

el.startButton.addEventListener("click", startSession);
el.resetButton.addEventListener("click", resetSession);
el.footerReset.addEventListener("click", resetSession);
el.presetClean.addEventListener("click", () => runPreset(PRESETS.clean));
el.presetWarning.addEventListener("click", () => runPreset(PRESETS.warning));

el.nextButton.addEventListener("click", () => {
  const value = el.answerInput.value.trim();
  if (!value) {
    showError("Please enter an answer before you continue.");
    return;
  }
  answerWith(value);
});

el.answerInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter") el.nextButton.click();
});

el.yesButton.addEventListener("click", () => answerWith(true));
el.noButton.addEventListener("click", () => answerWith(false));

showScreen("start");
