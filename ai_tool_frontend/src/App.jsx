import { useState, useCallback, useEffect } from "react";
import { ShieldAlert } from "lucide-react";
import { submitQuery } from "./api/client";
import { parseAnswer } from "./utils/parseAnswer";
import Navbar from "./components/Navbar";
import Sidebar from "./components/Sidebar";
import QueryInput from "./components/QueryInput";
import ResponsePanel from "./components/ResponsePanel";
import ClinicalReasoningPanel from "./components/ClinicalReasoningPanel";
import FollowUpQuestions from "./components/FollowUpQuestions";

export default function App() {
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState(null);
  const [sections, setSections] = useState(null);
  const [history, setHistory] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem("physio_recent_queries")) ?? [];
    } catch {
      return [];
    }
  });
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    try {
      localStorage.setItem("physio_recent_queries", JSON.stringify(history));
    } catch {}
  }, [history]);

  const handleSubmit = useCallback(async () => {
    const q = query.trim();
    if (!q || loading) return;
    setLoading(true);
    setError(null);
    setResponse(null);
    setSections(null);
    try {
      const data = await submitQuery(q);
      setResponse(data);
      setSections(parseAnswer(data.answer));
      setHistory((prev) => {
        const updated = [q, ...prev.filter((x) => x !== q)];
        return updated.slice(0, 20);
      });
    } catch (err) {
      setError(err?.response?.data?.detail ?? err.message ?? "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }, [query, loading]);

  const handleSelectQuery = useCallback((q) => {
    setQuery(q);
    setSidebarOpen(false);
  }, []);

  return (
    <div className="flex h-screen flex-col bg-slate-50">
      <Navbar sidebarOpen={sidebarOpen} onToggleSidebar={() => setSidebarOpen((v) => !v)} />

      <div className="flex flex-1 overflow-hidden">
        {/* Sidebar */}
        <Sidebar
          open={sidebarOpen}
          onClose={() => setSidebarOpen(false)}
          recentQueries={history}
          onSelectQuery={handleSelectQuery}
        />

        {/* Main content */}
        <main className="flex flex-1 flex-col gap-4 overflow-y-auto p-4 sm:p-6 lg:p-8">
          {/* Query input */}
          <QueryInput
            value={query}
            onChange={setQuery}
            onSubmit={handleSubmit}
            loading={loading}
          />

          {/* Error */}
          {error && (
            <div className="flex items-start gap-3 rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700">
              <ShieldAlert className="mt-0.5 h-4 w-4 flex-shrink-0" aria-hidden="true" />
              <span>{error}</span>
            </div>
          )}

          {/* Safety block */}
          {response && !response.is_safe && (
            <div className="flex items-start gap-3 rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800">
              <ShieldAlert className="mt-0.5 h-4 w-4 flex-shrink-0" aria-hidden="true" />
              <span>{response.safety_message ?? "This query was blocked by the clinical safety filter."}</span>
            </div>
          )}

          {/* Response area */}
          {response && response.is_safe && sections && (
            <>
              <ResponsePanel
                sections={sections}
                citations={response.citations ?? []}
                evidence={response.evidence ?? []}
              />

              <ClinicalReasoningPanel content={sections.clinicalReasoning} />

              <FollowUpQuestions
                questions={response.follow_up_questions ?? []}
                onSelect={(q) => {
                  setQuery(q);
                  window.scrollTo({ top: 0, behavior: "smooth" });
                }}
              />

              <p className="pb-4 text-center text-xs text-slate-400">
                PhysioDotAI is an educational tool for physiotherapy professionals. It does not replace clinical judgment.
              </p>
            </>
          )}

          {/* Loading skeleton */}
          {loading && (
            <div className="space-y-4">
              {[160, 340, 120].map((h, i) => (
                <div
                  key={i}
                  className="animate-pulse rounded-2xl bg-slate-200"
                  style={{ height: h }}
                />
              ))}
            </div>
          )}
        </main>
      </div>
    </div>
  );
}

