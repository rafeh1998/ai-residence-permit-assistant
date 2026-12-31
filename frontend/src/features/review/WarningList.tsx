import type { ReviewWarning } from "../../api/client";

interface WarningListProps {
  warnings: ReviewWarning[];
}

export function WarningList({ warnings }: WarningListProps) {
  if (warnings.length === 0) {
    return null;
  }

  return (
    <div className="warning" role="status">
      <strong>Check this before you continue.</strong>
      {warnings.map((warning) => (
        <p key={warning.id}>{warning.message}</p>
      ))}
    </div>
  );
}
