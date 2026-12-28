
import React, { useState } from "react";

const questions = [
  "Little interest or pleasure in doing things?",
  "Feeling down, depressed, or hopeless?",
  "Trouble falling or staying asleep, or sleeping too much?",
  "Feeling tired or having little energy?",
  "Poor appetite or overeating?",
  "Feeling bad about yourself — or that you are a failure?",
  "Trouble concentrating on things, such as reading or watching television?",
  "Moving or speaking so slowly that other people could have noticed? Or the opposite — being unusually fidgety or restless?",
  "Thoughts that you would be better off dead, or of hurting yourself in some way?"
];

const options = [
  "Not at all",
  "Several days",
  "More than half the days",
  "Nearly every day"
];

export default function PHQ9({ onComplete }) {
  const [answers, setAnswers] = useState(Array(9).fill(null));

  const score = answers.reduce((sum, value) => sum + (value ?? 0), 0);
  const completed = answers.every(value => value !== null);

  const getSeverity = () => {
    if (score <= 4) return "Minimal";
    if (score <= 9) return "Mild";
    if (score <= 14) return "Moderate";
    if (score <= 19) return "Moderately Severe";
    return "Severe";
  };

  const handleSubmit = () => {
    if (!completed) return;
    onComplete?.({ score, severity: getSeverity() });
  };
  const needsSupport = answers[8] !== null && answers[8] > 0;

  return (
    <section className="phq9-section">
      <h2>PHQ-9 Self-Assessment</h2>
      <p>Over the last 2 weeks, how often have you been bothered by the following problems?</p>

      {questions.map((question, index) => (
        <div className="phq9-question" key={index}>
          <p><strong>{index + 1}. {question}</strong></p>
          {options.map((option, value) => (
            <label key={value} className="phq9-option">
              <input
                type="radio"
                name={`question-${index}`}
                checked={answers[index] === value}
                onChange={() => {
                  const updated = [...answers];
                  updated[index] = value;
                  setAnswers(updated);
                }}
              />
              {option}
            </label>
          ))}
        </div>
      ))}

      {needsSupport && (
  <div className="safety-notice">
    <strong>You deserve support. ❤️</strong>
    <p>
      Your answer suggests you may be experiencing thoughts of self-harm.
      Consider reaching out to someone you trust or a qualified mental
      health professional as soon as possible.
    </p>
    <p>
      If you feel you may act on these thoughts or are in immediate danger,
      contact emergency services (112 in India) or go to the nearest hospital.
    </p>
  </div>
)}

      <p>Answered: {answers.filter(value => value !== null).length}/9</p>

      <button onClick={handleSubmit} disabled={!completed}>
        Submit Assessment
      </button>

      <p className="phq9-disclaimer">
        This questionnaire is a screening aid, not a diagnosis.
        Results should be reviewed with a qualified professional.
        If you may be in immediate danger, contact local emergency services.
      </p>
    </section>
  );
}
