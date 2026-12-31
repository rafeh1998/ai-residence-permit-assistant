import { useEffect } from "react";

import { ApiError, type Answers, type ApiClient } from "./api/client";
import { Button } from "./components/Button";
import { StartScreen } from "./components/StartScreen";
import { QuestionScreen } from "./features/flow/QuestionScreen";
import { SummaryScreen } from "./features/summary/SummaryScreen";
import { AppStateProvider, useAppState } from "./state/AppStateContext";

interface AppProps {
  api: ApiClient;
}

function errorMessage(error: unknown): string {
  if (error instanceof ApiError) {
    const messages = Object.values(error.fieldErrors).flat();
    if (messages.length > 0) {
      return messages.join(" ");
    }
    return error.message;
  }
  if (error instanceof Error) {
    return error.message;
  }
  return "Something went wrong. Please try again.";
}

function AppContent({ api }: AppProps) {
  const { state, dispatch } = useAppState();
  const { presets, screen, answers, error, busy, downloading } = state;

  useEffect(() => {
    let active = true;
    api
      .bootstrap()
      .then((result) => {
        if (active) {
          dispatch({ type: "set_presets", presets: result.presets });
        }
      })
      .catch((caught) => {
        if (active) {
          dispatch({ type: "set_error", message: errorMessage(caught) });
        }
      });
    return () => {
      active = false;
    };
  }, [api, dispatch]);

  async function openFlow(initialAnswers: Answers) {
    dispatch({ type: "set_busy", value: true });
    dispatch({ type: "set_error", message: "" });
    try {
      const result = await api.flow({
        answers: initialAnswers,
        action: { kind: "open" },
      });
      dispatch({
        type: "show_flow",
        screen: result.screen,
        answers: result.answers,
      });
    } catch (caught) {
      dispatch({ type: "set_error", message: errorMessage(caught) });
    } finally {
      dispatch({ type: "set_busy", value: false });
    }
  }

  function start() {
    void openFlow({});
  }

  function startPreset(initialAnswers: Answers) {
    void openFlow(initialAnswers);
  }

  async function submitAnswer(value: Answers[string]) {
    if (!screen || screen.kind !== "question") return;
    dispatch({ type: "set_busy", value: true });
    dispatch({ type: "set_error", message: "" });
    try {
      const question = screen.question;
      const validation = await api.validateAnswer(question.id, value);
      if (!validation.valid) {
        dispatch({
          type: "set_error",
          message: validation.errors.join(" "),
        });
        return;
      }
      const result = await api.flow({
        answers,
        action: {
          kind: screen.mode === "edit" ? "accept_edit" : "accept",
          question_id: question.id,
          value,
        },
      });
      dispatch({
        type: "show_flow",
        screen: result.screen,
        answers: result.answers,
      });
    } catch (caught) {
      dispatch({ type: "set_error", message: errorMessage(caught) });
    } finally {
      dispatch({ type: "set_busy", value: false });
    }
  }

  async function download() {
    dispatch({ type: "set_downloading", value: true });
    dispatch({ type: "set_error", message: "" });
    try {
      const pdf = await api.downloadPdf(answers);
      const url = URL.createObjectURL(pdf);
      const link = document.createElement("a");
      link.href = url;
      link.download = "residence-permit-form.pdf";
      link.click();
      URL.revokeObjectURL(url);
    } catch (caught) {
      dispatch({ type: "set_error", message: errorMessage(caught) });
    } finally {
      dispatch({ type: "set_downloading", value: false });
    }
  }

  function reset() {
    dispatch({ type: "reset" });
  }

  return (
    <main className="app">
      <header className="app-header">
        <h1>Residence Permit Assistant</h1>
        <p className="subtitle">One question at a time.</p>
      </header>

      {screen === null ? (
        <StartScreen
          presets={presets}
          busy={busy}
          error={error}
          onStart={start}
          onPreset={startPreset}
        />
      ) : screen.kind === "question" ? (
        <QuestionScreen
          screen={screen}
          error={error}
          busy={busy}
          onSubmit={submitAnswer}
        />
      ) : (
        <SummaryScreen
          screen={screen}
          error={error}
          downloading={downloading}
          onDownload={() => void download()}
          onReset={reset}
        />
      )}

      <footer className="app-footer">
        <Button variant="link" onClick={reset}>
          Reset session
        </Button>
      </footer>
    </main>
  );
}

export default function App({ api }: AppProps) {
  return (
    <AppStateProvider>
      <AppContent api={api} />
    </AppStateProvider>
  );
}
