import { useEffect, useState, type FormEvent } from "react";
import type { ShellStrings } from "../../i18n/en/shell";
import {
  askQuestion,
  getProvider,
  type Project,
  type ResearchAnswer,
} from "../../lib/api";

interface AssistantPanelProps {
  strings: ShellStrings;
  project: Project | null;
}

const statusLabel = (
  status: ResearchAnswer["claims"][number]["status"],
  strings: ShellStrings,
): string =>
  status === "verified"
    ? strings.assistant.verified
    : status === "partially_verified"
      ? strings.assistant.partiallyVerified
      : strings.assistant.unverified;

export function AssistantPanel({ strings, project }: AssistantPanelProps) {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState<ResearchAnswer | null>(null);
  const [configured, setConfigured] = useState<boolean | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [asking, setAsking] = useState(false);

  useEffect(() => {
    getProvider()
      .then((info) => setConfigured(info.configured))
      .catch(() => setConfigured(false));
  }, []);

  async function handleAsk(event: FormEvent) {
    event.preventDefault();
    if (!project || !question.trim()) return;
    setAsking(true);
    setError(null);
    try {
      setAnswer(await askQuestion(project.id, question.trim()));
    } catch (err) {
      setAnswer(null);
      setError(err instanceof Error ? err.message : strings.common.error);
    } finally {
      setAsking(false);
    }
  }

  return (
    <section aria-label={strings.assistant.title}>
      <h2 style={{ marginTop: 0 }}>{strings.assistant.title}</h2>
      {configured === false && <p>{strings.assistant.notConfigured}</p>}
      {!project && <p>{strings.documents.selectProjectFirst}</p>}
      {project && configured !== false && (
        <>
          <form onSubmit={handleAsk} style={{ display: "flex", gap: 8, marginBottom: 20 }}>
            <label htmlFor="qa-question" style={{ position: "absolute", left: -9999 }}>
              {strings.assistant.questionLabel}
            </label>
            <input
              id="qa-question"
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder={strings.assistant.questionPlaceholder}
              style={{
                flex: 1,
                padding: "8px 12px",
                borderRadius: "var(--rk-radius-control)",
                border: "1px solid var(--rk-border)",
                background: "var(--rk-surface)",
                color: "var(--rk-text)",
                font: "inherit",
              }}
            />
            <button type="submit" disabled={asking} style={primary}>
              {asking ? strings.assistant.asking : strings.assistant.ask}
            </button>
          </form>
          {error && <p role="alert" style={{ color: "var(--rk-danger)" }}>{error}</p>}
          {!answer && !error && <p>{strings.assistant.empty}</p>}
          {answer && (
            <div style={{ display: "grid", gap: 16 }}>
              <article
                style={{
                  padding: 16,
                  background: "var(--rk-surface)",
                  border: "1px solid var(--rk-border)",
                  borderRadius: "var(--rk-radius-card)",
                }}
              >
                <h3 style={{ margin: "0 0 8px", fontSize: 14 }}>
                  {strings.assistant.answer}
                </h3>
                <p style={{ margin: 0, lineHeight: 1.6 }}>
                  {answer.abstained
                    ? strings.assistant.abstained
                    : answer.answer}
                </p>
                <p style={{ margin: "8px 0 0", fontSize: 12, color: "var(--rk-text-muted)" }}>
                  {strings.assistant.model}: {answer.model} · {answer.provider}
                </p>
              </article>

              {answer.claims.length > 0 && (
                <div>
                  <h3 style={{ fontSize: 14 }}>{strings.assistant.evidence}</h3>
                  <ul style={{ listStyle: "none", margin: 0, padding: 0 }}>
                    {answer.claims.map((claim, index) => (
                      <li
                        key={`${claim.text}-${index}`}
                        style={{
                          padding: 12,
                          marginBottom: 8,
                          borderLeft: "3px solid var(--rk-info)",
                          background: "var(--rk-surface-muted)",
                        }}
                      >
                        <p style={{ margin: 0 }}>{claim.text}</p>
                        <p style={{ margin: "4px 0 0", fontSize: 12 }}>
                          {statusLabel(claim.status, strings)}
                          {claim.evidence_ids.length > 0 &&
                            ` · ${claim.evidence_ids.join(", ")}`}
                        </p>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {answer.limitations.length > 0 && (
                <div>
                  <h3 style={{ fontSize: 14 }}>{strings.assistant.limitations}</h3>
                  <ul style={{ color: "var(--rk-text-muted)", fontSize: 13 }}>
                    {answer.limitations.map((item, index) => (
                      <li key={index}>{item}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}
        </>
      )}
    </section>
  );
}

const primary: React.CSSProperties = {
  padding: "8px 16px",
  borderRadius: "var(--rk-radius-control)",
  border: "none",
  background: "var(--rk-primary)",
  color: "#fff",
  cursor: "pointer",
  font: "inherit",
};
