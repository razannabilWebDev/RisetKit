import { useEffect, useState } from "react";
import { fetchHealth, type HealthResponse } from "../lib/api";
import type { ShellStrings } from "../i18n/en/shell";

type HealthState =
  | { kind: "checking" }
  | { kind: "ok"; data: HealthResponse }
  | { kind: "degraded"; data: HealthResponse }
  | { kind: "unavailable" };

interface HealthBadgeProps {
  strings: ShellStrings;
}

/** API reachability with explicit checking, connected, degraded and error states. */
export function HealthBadge({ strings }: HealthBadgeProps) {
  const [state, setState] = useState<HealthState>({ kind: "checking" });

  useEffect(() => {
    const controller = new AbortController();
    fetchHealth(controller.signal)
      .then((data) => {
        setState(
          data.status === "ok"
            ? { kind: "ok", data }
            : { kind: "degraded", data },
        );
      })
      .catch((error: unknown) => {
        if (error instanceof Error && error.name === "AbortError") return;
        setState({ kind: "unavailable" });
      });
    return () => controller.abort();
  }, []);

  const label =
    state.kind === "checking"
      ? strings.health.checking
      : state.kind === "ok"
        ? strings.health.ok
        : state.kind === "degraded"
          ? strings.health.degraded
          : strings.health.unavailable;

  const tone =
    state.kind === "ok"
      ? "rk-badge-ok"
      : state.kind === "degraded"
        ? "rk-badge-warn"
        : state.kind === "unavailable"
          ? "rk-badge-error"
          : "";

  return (
    <span className={`rk-badge ${tone}`} role="status" aria-live="polite">
      <span className="rk-badge-dot" aria-hidden="true" />
      {label}
    </span>
  );
}
