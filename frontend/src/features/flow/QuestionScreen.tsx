import { useEffect, useState, type FormEvent } from "react";

import type {
  Answers,
  QuestionScreen as QuestionScreenData,
} from "../../api/client";
import type { components } from "../../api/schema";
import { Button } from "../../components/Button";
import { WarningList } from "../review/WarningList";

type QuestionView = components["schemas"]["QuestionView"];
type FieldValue =
  | string
  | boolean
  | string[]
  | Record<string, string | boolean>[];

interface QuestionScreenProps {
  screen: QuestionScreenData;
  error: string;
  busy: boolean;
  onSubmit: (value: Answers[string]) => void;
}

function initialAnswer(
  question: QuestionView,
  answer: Answers[string] | null | undefined,
): FieldValue {
  if (answer !== null && answer !== undefined) {
    return answer as FieldValue;
  }
  if (question.default !== null && question.default !== undefined) {
    return question.default as FieldValue;
  }
  if (question.type === "multichoice") {
    return [];
  }
  if (question.type === "text_list") {
    return Array.from({ length: Math.max(1, question.min_items) }, () => "");
  }
  if (question.type === "record_list") {
    return [];
  }
  if (question.type === "boolean") {
    return false;
  }
  return "";
}

function blankEntry(question: QuestionView): Record<string, string | boolean> {
  return Object.fromEntries(
    Object.entries(question.item_fields ?? {}).map(([fieldId, field]) => [
      fieldId,
      field.type === "boolean" ? false : "",
    ]),
  );
}

function cleanEntry(
  entry: Record<string, string | boolean>,
): Record<string, string | boolean> {
  return Object.fromEntries(
    Object.entries(entry).filter(([, value]) => value !== "" && value !== null),
  );
}

interface ItemFieldProps {
  field: QuestionView;
  entryLabel: string;
  value: FieldValue | undefined;
  onChange: (value: string | boolean) => void;
  idPrefix: string;
}

function ItemField({ field, entryLabel, value, onChange, idPrefix }: ItemFieldProps) {
  const label = `${entryLabel} ${field.text}`;
  const inputId = `${idPrefix}-${field.id}`;
  const choices = field.choices ?? [];

  if (field.type === "boolean") {
    return (
      <div className="answer-block">
        <span className="field-label">{label}</span>
        <Button
          variant={value === true ? "primary" : "secondary"}
          onClick={() => onChange(true)}
        >
          {label} Yes
        </Button>
        <Button
          variant={value === false ? "primary" : "secondary"}
          onClick={() => onChange(false)}
        >
          {label} No
        </Button>
      </div>
    );
  }

  if (field.type === "choice") {
    if (choices.length <= 4) {
      return (
        <fieldset className="choice-group">
          <legend>{label}</legend>
          {choices.map((choice) => (
            <label key={choice.value} className="choice">
              <input
                type="radio"
                name={inputId}
                value={choice.value}
                checked={value === choice.value}
                onChange={() => onChange(choice.value)}
              />
              {`${entryLabel} ${choice.label}`}
            </label>
          ))}
        </fieldset>
      );
    }
    return (
      <div className="field">
        <label htmlFor={inputId}>{label}</label>
        <select
          id={inputId}
          value={typeof value === "string" ? value : ""}
          onChange={(event) => onChange(event.target.value)}
        >
          <option value="">Choose an option</option>
          {choices.map((choice) => (
            <option key={choice.value} value={choice.value}>
              {choice.label}
            </option>
          ))}
        </select>
      </div>
    );
  }

  return (
    <div className="field">
      <label htmlFor={inputId}>{label}</label>
      <input
        id={inputId}
        type={field.type === "date" ? "date" : "text"}
        autoComplete="off"
        value={typeof value === "string" ? value : ""}
        onChange={(event) => onChange(event.target.value)}
      />
    </div>
  );
}

export function QuestionScreen({
  screen,
  error,
  busy,
  onSubmit,
}: QuestionScreenProps) {
  const { question } = screen;
  const choices = question.choices ?? [];
  const itemFields = question.item_fields ?? {};
  const [answer, setAnswer] = useState<FieldValue>(() =>
    initialAnswer(question, screen.answer),
  );

  useEffect(() => {
    setAnswer(initialAnswer(question, screen.answer));
  }, [question, screen.answer]);

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const value =
      question.type === "record_list"
        ? (answer as Record<string, string | boolean>[]).map(cleanEntry)
        : answer;
    onSubmit(value as Answers[string]);
  }

  function renderChoice() {
    const current = typeof answer === "string" ? answer : "";
    if (choices.length <= 4) {
      return (
        <fieldset className="choice-group">
          <legend className="visually-hidden">Your answer</legend>
          {choices.map((choice) => (
            <label key={choice.value} className="choice">
              <input
                type="radio"
                name="answer-radio"
                value={choice.value}
                checked={current === choice.value}
                onChange={() => setAnswer(choice.value)}
              />
              {choice.label}
            </label>
          ))}
        </fieldset>
      );
    }
    return (
      <div className="field">
        <label htmlFor="answer-input">Choose an option</label>
        <select
          id="answer-input"
          value={current}
          onChange={(event) => setAnswer(event.target.value)}
        >
          <option value="">Choose an option</option>
          {choices.map((choice) => (
            <option key={choice.value} value={choice.value}>
              {choice.label}
            </option>
          ))}
        </select>
      </div>
    );
  }

  function renderMultichoice() {
    const current = Array.isArray(answer) ? (answer as string[]) : [];
    return (
      <fieldset className="choice-group">
        <legend className="visually-hidden">Your answer</legend>
        {choices.map((choice) => (
          <label key={choice.value} className="choice">
            <input
              type="checkbox"
              value={choice.value}
              checked={current.includes(choice.value)}
              onChange={(event) =>
                setAnswer(
                  event.target.checked
                    ? [...current, choice.value]
                    : current.filter((item) => item !== choice.value),
                )
              }
            />
            {choice.label}
          </label>
        ))}
      </fieldset>
    );
  }

  function renderTextList() {
    const entries = Array.isArray(answer) ? (answer as string[]) : [];
    const max = question.max_items ?? entries.length;
    return (
      <div className="entries">
        {entries.map((entry, index) => (
          <div className="entry" key={`entry-${index}`}>
            <label htmlFor={`entry-${index}`}>{`Entry ${index + 1}`}</label>
            <input
              id={`entry-${index}`}
              type="text"
              autoComplete="off"
              value={entry}
              onChange={(event) =>
                setAnswer(
                  entries.map((item, itemIndex) =>
                    itemIndex === index ? event.target.value : item,
                  ),
                )
              }
            />
            <Button
              variant="link"
              disabled={entries.length <= question.min_items}
              onClick={() =>
                setAnswer(entries.filter((_, itemIndex) => itemIndex !== index))
              }
            >
              {`Remove entry ${index + 1}`}
            </Button>
          </div>
        ))}
        <Button
          variant="secondary"
          disabled={entries.length >= max}
          onClick={() => setAnswer([...entries, ""])}
        >
          Add entry
        </Button>
      </div>
    );
  }

  function renderRecordList() {
    const entries = Array.isArray(answer)
      ? (answer as Record<string, string | boolean>[])
      : [];
    const max = question.max_items ?? entries.length;
    return (
      <div className="entries">
        {entries.map((entry, index) => {
          const entryLabel = `Entry ${index + 1}`;
          return (
            <fieldset className="entry" key={`entry-${index}`}>
              <legend>{entryLabel}</legend>
              {Object.entries(itemFields).map(([fieldId, field]) => (
                <ItemField
                  key={fieldId}
                  field={field}
                  entryLabel={entryLabel}
                  value={entry[fieldId]}
                  idPrefix={`entry-${index}`}
                  onChange={(value) =>
                    setAnswer(
                      entries.map((item, itemIndex) =>
                        itemIndex === index
                          ? { ...item, [fieldId]: value }
                          : item,
                      ),
                    )
                  }
                />
              ))}
              <Button
                variant="link"
                onClick={() =>
                  setAnswer(entries.filter((_, itemIndex) => itemIndex !== index))
                }
              >
                {`Remove entry ${index + 1}`}
              </Button>
            </fieldset>
          );
        })}
        <Button
          variant="secondary"
          disabled={entries.length >= max}
          onClick={() => setAnswer([...entries, blankEntry(question)])}
        >
          Add entry
        </Button>
      </div>
    );
  }

  function renderControl() {
    if (question.type === "choice") {
      return renderChoice();
    }
    if (question.type === "multichoice") {
      return renderMultichoice();
    }
    if (question.type === "text_list") {
      return renderTextList();
    }
    if (question.type === "record_list") {
      return renderRecordList();
    }
    return (
      <div className="field">
        <label htmlFor="answer-input" className="visually-hidden">
          Your answer
        </label>
        <input
          id="answer-input"
          type={question.type === "date" ? "date" : "text"}
          autoComplete="off"
          value={typeof answer === "string" ? answer : ""}
          onChange={(event) => setAnswer(event.target.value)}
        />
      </div>
    );
  }

  return (
    <section className="screen" aria-labelledby="question-heading">
      <p className="section-title">{screen.progress.section}</p>
      <p className="progress">Question {screen.progress.number}</p>
      <h2 id="question-heading">{question.text}</h2>

      {question.type === "boolean" ? (
        <div className="answer-block">
          <Button disabled={busy} onClick={() => onSubmit(true)}>
            Yes
          </Button>
          <Button
            variant="secondary"
            disabled={busy}
            onClick={() => onSubmit(false)}
          >
            No
          </Button>
        </div>
      ) : (
        <form className="answer-block" onSubmit={submit}>
          {renderControl()}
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
