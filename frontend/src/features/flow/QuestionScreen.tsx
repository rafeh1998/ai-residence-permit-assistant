import { useEffect, useState, type FormEvent } from "react";

import type { Answers, QuestionScreen as QuestionScreenData } from "../../api/client";
import { Button } from "../../components/Button";
import { WarningList } from "../review/WarningList";

interface QuestionScreenProps {
  screen: QuestionScreenData;
  error: string;
  busy: boolean;
  onSubmit: (value: Answers[string]) => void;
}

export function QuestionScreen({
  screen,
  error,
  busy,
  onSubmit,
}: QuestionScreenProps) {
  const initialAnswer = typeof screen.answer === "string" ? screen.answer : "";
  const [textAnswer, setTextAnswer] = useState(initialAnswer);

  useEffect(() => {
    setTextAnswer(initialAnswer);
  }, [initialAnswer, screen.question.id]);

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    onSubmit(textAnswer);
  }

  return (
    <section className="screen" aria-labelledby="question-heading">
      <p className="progress">
        Question {screen.progress.number} of {screen.progress.total}
      </p>
      <h2 id="question-heading">{screen.question.text}</h2>

      {screen.question.type === "boolean" ? (
        <div className="answer-block">
          <Button disabled={busy} onClick={() => onSubmit(true)}>
            Yes
          </Button>
          <Button variant="secondary" disabled={busy} onClick={() => onSubmit(false)}>
            No
          </Button>
        </div>
      ) : (
        <form className="answer-block" onSubmit={submit}>
          <label htmlFor="answer-input" className="visually-hidden">
            Your answer
          </label>
          <input
            id="answer-input"
            type={screen.question.type === "date" ? "date" : "text"}
            autoComplete="off"
            value={textAnswer}
            onChange={(event) => setTextAnswer(event.target.value)}
          />
          <Button type="submit" disabled={busy}>
            {screen.mode === "edit" ? "Save" : "Next"}
          </Button>
        </form>
      )}

      {error ? (
        <p className="error" role="alert">
          {error}
        </p>
      ) : null}

      <WarningList warnings={screen.warnings ?? []} />
    </section>
  );
}
