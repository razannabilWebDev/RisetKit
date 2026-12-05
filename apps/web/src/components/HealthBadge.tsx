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

/** Shows API reachability with explicit checking/ok/degraded/error states. */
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

  const color =
    state.kind === "ok"
      ? "var(--rk-success)"
      : state.kind === "degraded"
        ? "var(--rk-warning)"
        : state.kind === "unavailable"
          ? "var(--rk-danger)"
          : "var(--rk-text-muted)";

  return (
    <span
      role="status"
      aria-live="polite"
      style={{
        display: "inline-flex",
        alignItems: "center",
        gap: 8,
        color: "var(--rk-text-muted)",
        fontSize: 12,
      }}
    >
      <span
        aria-hidden="true"
        style={{
          width: 8,
          height: 8,
          borderRadius: "50%",
          background: color,
        }}
      />
      {label}
    </span>
  );
}
