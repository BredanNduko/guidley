import { Sparkles } from "lucide-react";

export default function AnswerCard({ answer }) {
  return (
    <section className="card answer-card" aria-label="Answer">
      <h2 className="section-title">
        <Sparkles size={16} aria-hidden="true" />
        Answer
      </h2>
      <p className="answer-text">{answer}</p>
    </section>
  );
}
