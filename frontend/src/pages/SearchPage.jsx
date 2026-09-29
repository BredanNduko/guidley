import { useState } from "react";

import AnswerCard from "../components/AnswerCard.jsx";
import ErrorMessage from "../components/ErrorMessage.jsx";
import LoadingState from "../components/LoadingState.jsx";
import SearchBar from "../components/SearchBar.jsx";
import SourceCard from "../components/SourceCard.jsx";
import { searchQuestion } from "../services/api.js";

const EXAMPLE_QUESTIONS = [
  "How many annual leave days do employees receive?",
  "Who handles payroll questions?",
  "What should I do if I receive a suspicious email?",
];

export default function SearchPage() {
  const [question, setQuestion] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [lastQuestion, setLastQuestion] = useState("");

  async function runSearch(rawQuestion) {
    const trimmed = rawQuestion.trim();
    if (!trimmed) return;

    setLoading(true);
    setError("");
    setLastQuestion(trimmed);

    try {
      const data = await searchQuestion(trimmed);
      setResult(data);
    } catch (apiError) {
      setError(apiError.message);
    } finally {
      setLoading(false);
    }
  }

  const hasResult = Boolean(result) && !loading;
  const showEmptyState = !result && !loading && !error;

  return (
    <div className="page">
      <section className="hero">
        <h1 className="hero-title">What do you want to know?</h1>
        <p className="hero-subtitle">
          Ask a question about company policies, guides, and internal documents.
        </p>

        <SearchBar
          value={question}
          onChange={setQuestion}
          onSubmit={() => runSearch(question)}
          disabled={loading}
        />
      </section>

      {loading && <LoadingState message="Searching the knowledge base..." />}

      <ErrorMessage
        message={error}
        onRetry={lastQuestion ? () => runSearch(lastQuestion) : undefined}
      />

      {showEmptyState && (
        <section className="card empty-state">
          <h2 className="section-title">Ask Guidely a question</h2>
          <p className="muted">Search company knowledge, policies, guides, and FAQs.</p>

          <ul className="example-list">
            {EXAMPLE_QUESTIONS.map((example) => (
              <li key={example}>
                <button
                  type="button"
                  className="button example"
                  onClick={() => setQuestion(example)}
                >
                  {example}
                </button>
              </li>
            ))}
          </ul>
        </section>
      )}

      {hasResult && (
        <div className="results">
          <AnswerCard answer={result.answer} />

          {result.sources?.length > 0 && (
            <section aria-label="Sources">
              <h2 className="section-title">Sources</h2>
              <div className="source-list">
                {result.sources.map((source) => (
                  <SourceCard
                    key={`${source.filename}-${source.chunk_index}`}
                    source={source}
                  />
                ))}
              </div>
            </section>
          )}
        </div>
      )}
    </div>
  );
}
