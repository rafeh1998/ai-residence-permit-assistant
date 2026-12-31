import { useEffect, useState } from "react";

import {
  ApiError,
  type Answers,
  type ApiClient,
  type FlowResult,
} from "./api/client";
import type { components } from "./api/schema";
import { Button } from "./components/Button";
import { StartScreen } from "./components/StartScreen";
import { QuestionScreen } from "./features/flow/QuestionScreen";
import { SummaryScreen } from "./features/summary/SummaryScreen";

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

export default function App({ api }: AppProps) {
  const [presets, setPresets] = useState<
    components["schemas"]["BootstrapPreset"][]
  >([]);
  const [screen, setScreen] = useState<FlowResult["screen"] | null>(null);
  const [answers, setAnswers] = useState<Answers>({});
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [downloading, setDownloading] = useState(false);

  useEffect(() => {
    let active = true;
    api
      .bootstrap()
      .then((result) => {
        if (active) setPresets(result.presets);
      })
      .catch((caught) => {
        if (active) setError(errorMessage(caught));
      });
    return () => {
      active = false;
    };
  }, [api]);

  async function openFlow(initialAnswers: Answers) {
    setBusy(true);
    setError("");
    try {
      const result = await api.flow({
        answers: initialAnswers,
        action: { kind: "open" },
      });
      setAnswers(result.answers);
      setScreen(result.screen);
    } catch (caught) {
      setError(errorMessage(caught));
    } finally {
      setBusy(false);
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
    setBusy(true);
    setError("");
    try {
      const question = screen.question;
      const validation = await api.validateAnswer(question.id, value);
      if (!validation.valid) {
        setError(validation.errors.join(" "));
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
      setAnswers(result.answers);
      setScreen(result.screen);
    } catch (caught) {
      setError(errorMessage(caught));
    } finally {
      setBusy(false);
    }
  }

  async function download() {
    setDownloading(true);
    setError("");
    try {
      const pdf = await api.downloadPdf(answers);
      const url = URL.createObjectURL(pdf);
      const link = document.createElement("a");
      link.href = url;
      link.download = "residence-permit-form.pdf";
      link.click();
      URL.revokeObjectURL(url);
    } catch (caught) {
      setError(errorMessage(caught));
    } finally {
      setDownloading(false);
    }
  }

  function reset() {
    setScreen(null);
    setAnswers({});
    setError("");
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
