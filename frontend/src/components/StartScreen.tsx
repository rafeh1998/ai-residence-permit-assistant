import type { components } from "../api/schema";
import { Button } from "./Button";

interface StartScreenProps {
  presets: components["schemas"]["BootstrapPreset"][];
  busy: boolean;
  error: string;
  onStart: () => void;
  onPreset: (answers: components["schemas"]["BootstrapPreset"]["answers"]) => void;
}

export function StartScreen({
  presets,
  busy,
  error,
  onStart,
  onPreset,
}: StartScreenProps) {
  return (
    <section className="screen" aria-labelledby="start-heading">
      <h2 id="start-heading" className="visually-hidden">
        Start your application
      </h2>
      <p>Answer a few short questions. We will prepare your summary.</p>
      <Button disabled={busy} onClick={onStart}>
        Start
      </Button>

      {presets.length > 0 ? (
        <>
          <h2>Demo presets</h2>
          <div className="preset-buttons">
            {presets.map((preset) => (
              <Button
                key={preset.id}
                variant="secondary"
                disabled={busy}
                onClick={() => onPreset(preset.answers)}
              >
                {preset.label}
              </Button>
            ))}
          </div>
        </>
      ) : null}

      {error ? (
        <p className="error" role="alert">
          {error}
        </p>
      ) : null}
    </section>
  );
}
