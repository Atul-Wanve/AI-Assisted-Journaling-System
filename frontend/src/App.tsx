import { FormEvent, useEffect, useMemo, useState } from "react";
import { createEntry, fetchEntries, fetchInsights, analyzeText, Insight, JournalEntry, AnalyzeResponse } from "./api";
import "./styles.css";

function formatDate(iso: string) {
  const d = new Date(iso);
  return d.toLocaleString();
}

function sentimentColor(label?: string) {
  switch (label) {
    case "positive":
      return "#1b5e20";
    case "negative":
      return "#b71c1c";
    default:
      return "#0d47a1";
  }
}

export default function App() {
  const [entries, setEntries] = useState<JournalEntry[]>([]);
  const [insights, setInsights] = useState<Insight | null>(null);
  const [loading, setLoading] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const [formUserId, setFormUserId] = useState("user1");
  const [formTitle, setFormTitle] = useState("");
  const [formContent, setFormContent] = useState("");
  const [formAmbience, setFormAmbience] = useState<string>("");
  const [analysisResult, setAnalysisResult] = useState<AnalyzeResponse | null>(null);

  const loadData = async () => {
    setLoading(true);
    try {
      const [entriesRes, insightsRes] = await Promise.all([
        fetchEntries(formUserId), 
        fetchInsights(formUserId)
      ]);
      setEntries(entriesRes);
      setInsights(insightsRes);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadData();
  }, []);

  const onSubmit = async (event: FormEvent) => {
    event.preventDefault();
    if (!formContent.trim()) return;

    setLoading(true);
    try {
      await createEntry({
        user_id: formUserId,
        title: formTitle.trim() || undefined,
        content: formContent,
        ambience: formAmbience.trim() || undefined,
      });
      setFormTitle("");
      setFormContent("");
      setFormAmbience("");
      setAnalysisResult(null);
      await loadData();
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleAnalyze = async () => {
    if (!formContent.trim()) return;
    
    setAnalyzing(true);
    try {
      const result = await analyzeText(formContent);
      setAnalysisResult(result);
    } catch (err) {
      console.error(err);
    } finally {
      setAnalyzing(false);
    }
  };

  const sentimentSummary = useMemo(() => {
    if (!insights) return null;
    return (
      <div className="insights">
        <h2>Insights</h2>
        <div className="stats">
          <div>
            <span className="label">Total entries</span>
            <span className="value">{insights.total_entries}</span>
          </div>
          <div>
            <span className="label">Top emotion</span>
            <span className="value" style={{ color: sentimentColor(insights.top_emotion) }}>
              {insights.top_emotion}
            </span>
          </div>
          <div>
            <span className="label">Most used ambience</span>
            <span className="value">{insights.most_used_ambience || "None"}</span>
          </div>
          <div>
            <span className="label">Recent keywords</span>
            <span className="value">
              {insights.recent_keywords.length > 0 ? insights.recent_keywords.join(", ") : "None"}
            </span>
          </div>
        </div>
      </div>
    );
  }, [insights]);

  return (
    <div className="app">
      <header className="header">
        <h1>AI-Assisted Journaling</h1>
        <p>Write about your day, and get simple mood insights.</p>
      </header>

      <main>
        <section className="create">
          <h2>Create a new entry</h2>
          <form onSubmit={onSubmit} className="entry-form">
            <label>
              User ID
              <input
                value={formUserId}
                onChange={(e) => setFormUserId(e.target.value)}
                placeholder="e.g., user1"
                required
              />
            </label>
            <label>
              Title (optional)
              <input
                value={formTitle}
                onChange={(e) => setFormTitle(e.target.value)}
                placeholder="e.g., Morning reflection"
              />
            </label>
            <label>
              Ambience (optional)
              <input
                value={formAmbience}
                onChange={(e) => setFormAmbience(e.target.value)}
                placeholder="e.g., quiet morning, busy afternoon"
              />
            </label>
            <label>
              Content
              <textarea
                value={formContent}
                onChange={(e) => setFormContent(e.target.value)}
                placeholder="How was your day? What are you feeling?"
                rows={5}
              />
            </label>

            <div className="form-actions">
              <button 
                type="button" 
                onClick={handleAnalyze}
                disabled={analyzing || !formContent.trim()}
                className="analyze-btn"
              >
                {analyzing ? "Analyzing…" : "Analyze Text"}
              </button>
              <button type="submit" disabled={loading || !formContent.trim()}>
                {loading ? "Saving…" : "Save entry"}
              </button>
            </div>

            {analysisResult && (
              <div className="analysis-result">
                <h3>Analysis Result</h3>
                <div className="analysis-details">
                  <div className="analysis-item">
                    <span className="label">Emotion:</span>
                    <span className="value" style={{ color: sentimentColor(analysisResult.emotion) }}>
                      {analysisResult.emotion}
                    </span>
                  </div>
                  <div className="analysis-item">
                    <span className="label">Keywords:</span>
                    <span className="value">{analysisResult.keywords.join(", ")}</span>
                  </div>
                  <div className="analysis-item">
                    <span className="label">Summary:</span>
                    <span className="value">{analysisResult.summary}</span>
                  </div>
                </div>
              </div>
            )}
          </form>
        </section>

        {sentimentSummary}

        <section className="entries">
          <h2>Recent entries</h2>
          {entries.length === 0 ? (
            <p>No entries yet. Write something to get started.</p>
          ) : (
            entries.map((entry) => (
              <article key={entry.id} className="entry">
                <header className="entry-header">
                  <div>
                    <h3>{entry.title || "(no title)"}</h3>
                    <div className="meta">
                      {formatDate(entry.created_at)} • {entry.user_id}
                      {entry.ambience && ` • ${entry.ambience}`}
                    </div>
                  </div>
                  <span
                    className="mood"
                    style={{ backgroundColor: sentimentColor(entry.mood_label) }}
                  >
                    {entry.mood_label || "unknown"}
                  </span>
                </header>
                <p className="content">{entry.content}</p>
              </article>
            ))
          )}
        </section>
      </main>

      <footer className="footer">
        <small>
          Tip: This prototype features emotion analysis with keyword extraction and summaries.
        </small>
      </footer>
    </div>
  );
}
