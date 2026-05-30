import { AlertCircle, BookOpen, CheckCircle2, Loader2, Search } from "lucide-react";
import React from "react";
import { useEffect, useState } from "react";

import { askQuestion, checkApiHealth } from "./api.js";


const exampleQuestions = [
  "What should a study permit applicant show?",
  "What does the document say about financial support?",
  "What affects work permit eligibility?",
];


function clampTopK(value) {
  // Keeps retrieval useful and prevents sending invalid top_k values to FastAPI.
  if (Number.isNaN(value)) {
    return 1;
  }

  return Math.min(Math.max(value, 1), 10);
}


function App() {
  // Stores the user's question, retrieval size, API status, and latest answer state.
  const [question, setQuestion] = useState(exampleQuestions[0]);
  const [topK, setTopK] = useState(3);
  const [apiStatus, setApiStatus] = useState("checking");
  const [answer, setAnswer] = useState("");
  const [citations, setCitations] = useState([]);
  const [confidenceScore, setConfidenceScore] = useState(null);
  const [errorMessage, setErrorMessage] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    // Checks the backend once when the page loads.
    checkApiHealth()
      .then(() => setApiStatus("online"))
      .catch(() => setApiStatus("offline"));
  }, []);

  async function handleSubmit(event) {
    // Prevents a full page reload and sends the question to the backend.
    event.preventDefault();
    const safeTopK = clampTopK(topK);

    if (!question.trim()) {
      setErrorMessage("Enter a question first.");
      return;
    }

    if (safeTopK !== topK) {
      setTopK(safeTopK);
    }

    setIsLoading(true);
    setErrorMessage("");

    try {
      const result = await askQuestion(question, safeTopK);
      setAnswer(result.answer);
      setCitations(result.citations || []);
      setConfidenceScore(result.confidence_score);
    } catch (error) {
      setAnswer("");
      setCitations([]);
      setConfidenceScore(null);
      setErrorMessage(error.message);
    } finally {
      setIsLoading(false);
    }
  }

  function handleExampleClick(nextQuestion) {
    // Lets a learner quickly test known queries without typing.
    setQuestion(nextQuestion);
  }

  return (
    <main className="app-shell">
      <section className="workspace">
        <header className="topbar">
          <div>
            <p className="eyebrow">Hybrid RAG Lab</p>
            <h1>Canadian Immigration Policy Assistant</h1>
          </div>

          <div className={`api-pill ${apiStatus}`}>
            {apiStatus === "online" ? <CheckCircle2 size={16} /> : <AlertCircle size={16} />}
            <span>{apiStatus === "checking" ? "Checking API" : `API ${apiStatus}`}</span>
          </div>
        </header>

        <section className="query-panel">
          <form onSubmit={handleSubmit}>
            <label htmlFor="question">Question</label>
            <textarea
              id="question"
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="Ask about a Canadian immigration policy document..."
              rows={4}
            />

            <div className="form-row">
              <label htmlFor="topK">Top chunks</label>
              <input
                id="topK"
                type="number"
                min="1"
                max="10"
                value={topK}
                onChange={(event) => setTopK(clampTopK(Number(event.target.value)))}
              />

              <button type="submit" disabled={isLoading}>
                {isLoading ? <Loader2 className="spin" size={18} /> : <Search size={18} />}
                <span>{isLoading ? "Searching" : "Ask"}</span>
              </button>
            </div>
          </form>

          <div className="examples" aria-label="Example questions">
            {exampleQuestions.map((example) => (
              <button key={example} type="button" onClick={() => handleExampleClick(example)}>
                {example}
              </button>
            ))}
          </div>
        </section>

        {errorMessage && (
          <section className="notice error">
            <AlertCircle size={18} />
            <p>{errorMessage}</p>
          </section>
        )}

        <section className="answer-section">
          <div className="answer-header">
            <h2>Answer</h2>
            {confidenceScore !== null && (
              <span className="score">BM25 score: {Number(confidenceScore).toFixed(4)}</span>
            )}
          </div>
          <p className={answer ? "answer-text" : "empty-text"}>
            {answer || "Ask a question to retrieve relevant chunks and generate an answer."}
          </p>
        </section>

        <section className="citations-section">
          <div className="section-title">
            <BookOpen size={18} />
            <h2>Citations</h2>
          </div>

          {citations.length === 0 ? (
            <p className="empty-text">No citations returned yet.</p>
          ) : (
            <div className="citation-list">
              {citations.map((citation) => (
                <article className="citation-card" key={citation.chunk_id}>
                  <div className="citation-meta">
                    <strong>{citation.document}</strong>
                    <span>Page {citation.page || "unknown"}</span>
                  </div>
                  <p>{citation.text}</p>
                </article>
              ))}
            </div>
          )}
        </section>
      </section>
    </main>
  );
}


export default App;
