import { useEffect, useState, type FormEvent } from "react";
import { ArrowUpRight, Info } from "lucide-react";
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

const statusTone = (
  status: ResearchAnswer["claims"][number]["status"],
): string =>
  status === "verified"
    ? "rk-badge-ok"
    : status === "partially_verified"
      ? "rk-badge-warn"
      : "rk-badge-error";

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
    let active = true;
    getProvider()
      .then((info) => {
        if (active) setConfigured(info.configured);
      })
      .catch(() => {
        if (active) setConfigured(false);
      });
    return () => {
      active = false;
    };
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
      <h2 className="rk-section-title">{strings.assistant.title}</h2>
      {configured === false && (
        <p className="rk-alert rk-alert-info">{strings.assistant.notConfigured}</p>
      )}
      {!project && <p className="rk-empty">{strings.documents.selectProjectFirst}</p>}
      {project && configured !== false && (
        <>
          <form className="rk-form-row" onSubmit={handleAsk}>
            <label className="rk-visually-hidden" htmlFor="qa-question">
              {strings.assistant.questionLabel}
            </label>
            <input
              id="qa-question"
              className="rk-input"
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder={strings.assistant.questionPlaceholder}
            />
            <button className="rk-btn rk-btn-primary" type="submit" disabled={asking}>
              <ArrowUpRight className="rk-nav-icon" size={16} strokeWidth={1.5} aria-hidden="true" />
              {asking ? strings.assistant.asking : strings.assistant.ask}
            </button>
          </form>
          {error && <p className="rk-alert rk-alert-error" role="alert">{error}</p>}
          {!answer && !error && <p className="rk-empty">{strings.assistant.empty}</p>}

          {answer && (
            <div style={{ display: "grid", gap: 20 }}>
              <article className="rk-card">
                <h3 className="rk-h3">{strings.assistant.answer}</h3>
                <p style={{ margin: 0, fontSize: 15, lineHeight: 1.7 }}>
                  {answer.abstained
                    ? strings.assistant.abstained
                    : answer.answer}
                </p>
                <p className="rk-row-meta" style={{ marginTop: 12 }}>
                  {strings.assistant.model}: <span className="rk-mono">{answer.model}</span>
                  {" · "}
                  <span className="rk-mono">{answer.provider}</span>
                </p>
              </article>

              {answer.claims.length > 0 && (
                <div>
                  <h3 className="rk-h3">{strings.assistant.evidence}</h3>
                  {answer.claims.map((claim, index) => (
                    <div key={`${claim.text}-${index}`} className="rk-evidence">
                      <p className="rk-evidence-text">{claim.text}</p>
                      <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
                        <span className={`rk-badge ${statusTone(claim.status)}`}>
                          <span className="rk-badge-dot" aria-hidden="true" />
                          {statusLabel(claim.status, strings)}
                        </span>
                        {claim.evidence_ids.length > 0 && (
                          <span className="rk-evidence-ids rk-mono">
                            {claim.evidence_ids.join(" · ")}
                          </span>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              )}

              {answer.limitations.length > 0 && (
                <div>
                  <h3 className="rk-h3">{strings.assistant.limitations}</h3>
                  <div className="rk-alert rk-alert-info">
                    <Info className="rk-nav-icon" size={16} strokeWidth={1.5} aria-hidden="true" style={{ display: "inline", verticalAlign: "-3px", marginRight: 8 }} />
                    <ul style={{ margin: 0, paddingLeft: 20, color: "var(--rk-text-muted)", fontSize: 13 }}>
                      {answer.limitations.map((item, index) => (
                        <li key={index}>{item}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              )}
            </div>
          )}
        </>
      )}
    </section>
  );
}
