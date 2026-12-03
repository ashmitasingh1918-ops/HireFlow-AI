
import { useEffect, useState } from "react";
import { getCandidates, getJobs, runRecruitment } from "./api";

function App() {
  const [candidates, setCandidates] = useState([]);
  const [jobs, setJobs] = useState([]);
  const [file, setFile] = useState(null);
  const [jobId, setJobId] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function loadData() {
    try {
      const [candidateResponse, jobResponse] = await Promise.all([
        getCandidates(),
        getJobs()
      ]);

      setCandidates(candidateResponse.data.candidates);
      setJobs(jobResponse.data.jobs);
    } catch {
      setError("Backend connection failed.");
    }
  }

  useEffect(() => {
    loadData();
  }, []);

  async function handleSubmit(e) {
    e.preventDefault();

    if (!file || !jobId) {
      setError("Please select a PDF resume and a job.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await runRecruitment(file, jobId);
      setResult(response.data);
      await loadData();
    } catch (err) {
      setError(
        err.response?.data?.detail || "Recruitment workflow failed."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <main style={{ maxWidth: 900, margin: "40px auto", padding: 20 }}>
      <h1>HireFlow AI</h1>
      <p>AI-Powered Multi-Agent Recruitment Platform</p>

      <hr />

      <h2>Recruiter Dashboard</h2>
      <p>Total Candidates: {candidates.length}</p>
      <p>Total Jobs: {jobs.length}</p>

      <h2>Run AI Recruitment</h2>

      <form onSubmit={handleSubmit}>
        <div style={{ marginBottom: 15 }}>
          <label>Upload Candidate Resume (PDF)</label>
          <br />
          <input
            type="file"
            accept=".pdf,application/pdf"
            onChange={(e) => setFile(e.target.files[0] || null)}
          />
        </div>

        <div style={{ marginBottom: 15 }}>
          <label>Select Job</label>
          <br />
          <select
            value={jobId}
            onChange={(e) => setJobId(e.target.value)}
          >
            <option value="">Choose a job</option>
            {jobs.map((job) => (
              <option key={job.id} value={job.id}>
                {job.title} (ID: {job.id})
              </option>
            ))}
          </select>
        </div>

        <button type="submit" disabled={loading}>
          {loading ? "Processing..." : "Run AI Recruitment"}
        </button>
      </form>

      {error && <p style={{ color: "red" }}>{error}</p>}

      {result && (
        <section>
          <h2>Recruitment Results</h2>
          <p>Candidate: {result.evaluation.candidate}</p>
          <p>Job: {result.evaluation.job}</p>
          <h3>Match Score: {result.evaluation.match_score}/100</h3>

          <h3>Strengths</h3>
          <ul>
            {result.evaluation.evaluation.strengths.map((item, i) => (
              <li key={i}>{item}</li>
            ))}
          </ul>

          <h3>Missing Skills</h3>
          <ul>
            {result.evaluation.evaluation.missing_skills.map((item, i) => (
              <li key={i}>{item}</li>
            ))}
          </ul>

          <h3>Recommendation</h3>
          <p>{result.evaluation.evaluation.recommendation}</p>

          <h3>Interview Email Draft</h3>
          <p><strong>{result.email_draft.subject}</strong></p>
          <pre style={{ whiteSpace: "pre-wrap" }}>
            {result.email_draft.body}
          </pre>
        </section>
      )}
    </main>
  );
}

export default App;
