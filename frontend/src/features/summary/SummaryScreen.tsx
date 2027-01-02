import type { SummaryScreen as SummaryScreenData } from "../../api/client";
import { Button } from "../../components/Button";
import { WarningList } from "../review/WarningList";

interface SummaryScreenProps {
  screen: SummaryScreenData;
  error: string;
  downloading: boolean;
  onDownload: () => void;
  onReset: () => void;
}

export function SummaryScreen({
  screen,
  error,
  downloading,
  onDownload,
  onReset,
}: SummaryScreenProps) {
  return (
    <section className="screen" aria-labelledby="summary-heading">
      <h2 id="summary-heading">Your summary</h2>

      <WarningList warnings={screen.warnings ?? []} />

      {screen.sections.map((section) => (
        <section className="summary-section" key={section.title}>
          <h3>{section.title}</h3>
          <dl className="summary-list">
            {section.items.map((item) => (
              <div className="summary-row" key={item.id}>
                <dt>{item.label}</dt>
                <dd>{String(item.value ?? "")}</dd>
              </div>
            ))}
          </dl>
        </section>
      ))}

      {error ? (
        <p className="error" role="alert">
          {error}
        </p>
      ) : null}

      <Button disabled={downloading} onClick={onDownload}>
        {downloading ? "Preparing PDF..." : "Download PDF"}
      </Button>
      <Button variant="secondary" onClick={onReset}>
        Start over
      </Button>
    </section>
  );
}
