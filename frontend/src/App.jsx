
import "./App.css";
import { useEffect, useState } from "react";
import {
  LayoutDashboard,
  Users,
  BriefcaseBusiness,
  FileUp,
  BrainCircuit,
  Mail,
  Bell,
  Search,
  ChevronRight,
  Upload,
  CheckCircle2,
  AlertCircle,
  LoaderCircle,
  Sparkles,
  ArrowUpRight,
  FileText,
  Target,
  Menu,
  X,
} from "lucide-react";

import {
  getCandidates,
  getJobs,
  runRecruitment,
  managerRequest,
  runCopilot,
} from "./api";

function App() {
  const [candidates, setCandidates] = useState([]);
  const [jobs, setJobs] = useState([]);
  const [file, setFile] = useState(null);
  const [jobId, setJobId] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [activePage, setActivePage] = useState("Dashboard");
  const [search, setSearch] = useState("");
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const [managerInput, setManagerInput] = useState("");
  const [managerLoading, setManagerLoading] = useState(false);
  const [managerMessage, setManagerMessage] = useState("");

  const [copilotJobId, setCopilotJobId] = useState("");
  const [copilotLimit, setCopilotLimit] = useState(3);
  const [copilotResult, setCopilotResult] = useState(null);
  const [copilotLoading, setCopilotLoading] = useState(false);

  async function loadData() {
    try {
      const [candidateResponse, jobResponse] = await Promise.all([
        getCandidates(),
        getJobs(),
      ]);

      setCandidates(candidateResponse.data.candidates || []);
      setJobs(jobResponse.data.jobs || []);
      setError("");
    } catch (err) {
      console.error(err);
      setError(
        "Unable to connect to the backend. Make sure the API server is running."
      );
    }
  }

  useEffect(() => {
    loadData();
  }, []);

  const navigation = [
    { name: "Dashboard", icon: LayoutDashboard },
    { name: "Candidates", icon: Users },
    { name: "Jobs", icon: BriefcaseBusiness },
    { name: "AI Recruitment", icon: BrainCircuit },
    { name: "Recruitment Copilot", icon: Sparkles },
  ];

  const filteredCandidates = candidates.filter((candidate) =>
    `${candidate.name || ""} ${candidate.email || ""}`
      .toLowerCase()
      .includes(search.toLowerCase())
  );

  const filteredJobs = jobs.filter((job) =>
    `${job.title || ""} ${job.department || ""}`
      .toLowerCase()
      .includes(search.toLowerCase())
  );

  const evaluation = result?.evaluation?.evaluation;
  const matchScore = Number(result?.evaluation?.match_score || 0);

  function navigate(page) {
    setActivePage(page);
    setSearch("");
    setSidebarOpen(false);
    setError("");
  }

  async function handleSubmit(e) {
    e.preventDefault();

    if (!file || !jobId) {
      setError("Please select a PDF resume and a job.");
      return;
    }

    if (
      file.type !== "application/pdf" &&
      !file.name.toLowerCase().endsWith(".pdf")
    ) {
      setError("Only PDF resumes are supported.");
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
      console.error(err);
      setError(
        err.response?.data?.detail ||
          "Recruitment workflow failed. Please try again."
      );
    } finally {
      setLoading(false);
    }
  }

  async function handleManagerRequest(e) {
    e.preventDefault();

    if (!managerInput.trim()) return;

    setManagerLoading(true);
    setManagerMessage("");
    setError("");

    try {
      const response = await managerRequest(managerInput);
      setManagerMessage(response.data.message);
      setManagerInput("");
      await loadData();
    } catch (err) {
      console.error(err);
      setError(
        err.response?.data?.detail || "Manager Agent request failed."
      );
    } finally {
      setManagerLoading(false);
    }
  }

  async function handleCopilotRun(e) {
    e.preventDefault();

    if (!copilotJobId) {
      setError("Please select a job for Recruitment Copilot.");
      return;
    }

    setCopilotLoading(true);
    setError("");
    setCopilotResult(null);

    try {
      const response = await runCopilot(
        copilotJobId,
        copilotLimit
      );

      setCopilotResult(response.data);
      await loadData();
    } catch (err) {
      console.error(err);
      setError(
        err.response?.data?.detail ||
          "Recruitment Copilot failed. Please try again."
      );
    } finally {
      setCopilotLoading(false);
    }
  }

  return (
    <div className="app-shell">
      {sidebarOpen && (
        <button
          className="mobile-overlay"
          onClick={() => setSidebarOpen(false)}
          aria-label="Close navigation"
        />
      )}

      <aside className={`sidebar ${sidebarOpen ? "sidebar-open" : ""}`}>
        <div className="brand">
          <div className="brand-icon">
            <BrainCircuit size={25} />
          </div>

          <div>
            <h2>
              HireFlow<span>AI</span>
            </h2>
            <p>SMART RECRUITMENT</p>
          </div>

          <button
            className="sidebar-close"
            onClick={() => setSidebarOpen(false)}
            aria-label="Close menu"
          >
            <X size={20} />
          </button>
        </div>

        <div className="sidebar-label">WORKSPACE</div>

        <nav className="navigation">
          {navigation.map((item) => {
            const Icon = item.icon;

            return (
              <button
                key={item.name}
                className={`nav-item ${
                  activePage === item.name ? "active" : ""
                }`}
                onClick={() => navigate(item.name)}
              >
                <Icon size={19} />
                <span>{item.name}</span>

                {activePage === item.name && (
                  <ChevronRight size={16} className="nav-arrow" />
                )}
              </button>
            );
          })}
        </nav>

        <div className="sidebar-bottom">
          <div className="ai-card">
            <div className="ai-card-icon">
              <Sparkles size={18} />
            </div>
            <h4>AI-powered hiring</h4>
            <p>
              Find better candidates with intelligent resume analysis.
            </p>
          </div>

          <div className="profile">
            <div className="profile-avatar">HR</div>
            <div>
              <strong>Recruiter</strong>
              <span>Workspace</span>
            </div>
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="topbar-left">
            <button
              className="mobile-menu"
              onClick={() => setSidebarOpen(true)}
              aria-label="Open navigation"
            >
              <Menu size={22} />
            </button>

            <div>
              <div className="breadcrumb">
                Workspace / {activePage}
              </div>
              <h1>{activePage}</h1>
            </div>
          </div>

          <div className="topbar-right">
            <div className="system-status">
              <span className="status-dot" />
              AI Workspace
            </div>

            <button className="icon-button" aria-label="Notifications">
              <Bell size={19} />
            </button>

            <div className="top-avatar">HR</div>
          </div>
        </header>

        <div className="page-content">
          {error && (
            <div className="alert-error">
              <AlertCircle size={18} />
              <span>{error}</span>
              <button
                onClick={() => setError("")}
                aria-label="Dismiss"
              >
                <X size={17} />
              </button>
            </div>
          )}

          {/* DASHBOARD */}

          {activePage === "Dashboard" && (
            <>
              <section className="welcome-section">
                <div>
                  <span className="eyebrow">
                    RECRUITMENT OVERVIEW
                  </span>
                  <h2>Welcome to your workspace</h2>
                  <p>
                    Manage candidates, explore job openings, and let AI
                    simplify your recruitment process.
                  </p>
                </div>

                <button
                  className="primary-button"
                  onClick={() => navigate("AI Recruitment")}
                >
                  <Sparkles size={17} />
                  Start AI Recruitment
                </button>
              </section>

              <section className="stats-grid">
                <StatCard
                  icon={<Users size={21} />}
                  label="Total Candidates"
                  value={candidates.length}
                  color="purple"
                  description="Registered candidates"
                />

                <StatCard
                  icon={<BriefcaseBusiness size={21} />}
                  label="Active Jobs"
                  value={jobs.length}
                  color="blue"
                  description="Available job records"
                />

                <StatCard
                  icon={<Target size={21} />}
                  label="Latest Match Score"
                  value={result ? `${matchScore}%` : "—"}
                  color="green"
                  description="Most recent AI evaluation"
                />

                <StatCard
                  icon={<BrainCircuit size={21} />}
                  label="AI Engine"
                  value="Active"
                  color="orange"
                  description="Recruitment intelligence"
                />
              </section>

              {/* MANAGER AGENT */}

              <section className="panel manager-panel">
                <div className="panel-heading">
                  <div>
                    <span className="eyebrow">
                      AI MANAGEMENT ASSISTANT
                    </span>
                    <h3>Create Jobs & Register Candidates</h3>
                    <p>
                      Describe what you want. The Manager Agent will
                      handle it.
                    </p>
                  </div>

                  <div className="panel-icon purple-icon">
                    <BrainCircuit size={22} />
                  </div>
                </div>

                <form onSubmit={handleManagerRequest}>
                  <label className="field-label">
                    Your instruction
                  </label>

                  <textarea
                    className="manager-input"
                    value={managerInput}
                    onChange={(e) => setManagerInput(e.target.value)}
                    placeholder="Example: Create a Python Developer job requiring Python, FastAPI and SQL..."
                    rows={4}
                  />

                  <button
                    className="primary-button run-button"
                    type="submit"
                    disabled={managerLoading}
                  >
                    {managerLoading ? (
                      <LoaderCircle className="spin" size={18} />
                    ) : (
                      <Sparkles size={18} />
                    )}

                    {managerLoading
                      ? "Processing..."
                      : "Send to Manager Agent"}
                  </button>
                </form>

                {managerMessage && (
                  <div className="manager-success">
                    <CheckCircle2 size={18} />
                    {managerMessage}
                  </div>
                )}
              </section>

              <section className="dashboard-grid">
                <div className="panel recruitment-panel">
                  <div className="panel-heading">
                    <div>
                      <span className="eyebrow">
                        AUTOMATED WORKFLOW
                      </span>
                      <h3>Run AI Recruitment</h3>
                      <p>
                        Upload a resume and select a job to begin.
                      </p>
                    </div>

                    <div className="panel-icon purple-icon">
                      <BrainCircuit size={22} />
                    </div>
                  </div>

                  <form onSubmit={handleSubmit}>
                    <label className="field-label">
                      Candidate Resume
                    </label>

                    <ResumeUpload
                      file={file}
                      setFile={setFile}
                    />

                    <label className="field-label job-label">
                      Select Job Position
                    </label>

                    <JobSelect
                      jobs={jobs}
                      value={jobId}
                      onChange={setJobId}
                    />

                    <button
                      className="primary-button run-button"
                      type="submit"
                      disabled={loading}
                    >
                      {loading ? (
                        <>
                          <LoaderCircle
                            className="spin"
                            size={18}
                          />
                          Processing Resume...
                        </>
                      ) : (
                        <>
                          <Sparkles size={18} />
                          Run AI Recruitment
                          <ArrowUpRight size={17} />
                        </>
                      )}
                    </button>
                  </form>

                  <div className="workflow-note">
                    <CheckCircle2 size={16} />
                    Resume parsing · AI matching · Interview email drafting
                  </div>
                </div>

                <div className="panel activity-panel">
                  <div className="panel-heading">
                    <div>
                      <span className="eyebrow">
                        WORKSPACE SUMMARY
                      </span>
                      <h3>Recruitment Activity</h3>
                      <p>Your current platform data.</p>
                    </div>
                  </div>

                  <ActivityRow
                    icon={<Users size={19} />}
                    title="Candidate profiles"
                    description="Available in your database"
                    value={candidates.length}
                    color="purple-icon"
                  />

                  <ActivityRow
                    icon={<BriefcaseBusiness size={19} />}
                    title="Job openings"
                    description="Available for matching"
                    value={jobs.length}
                    color="blue-icon"
                  />

                  <ActivityRow
                    icon={<BrainCircuit size={19} />}
                    title="Latest AI evaluation"
                    description={
                      result
                        ? "Evaluation completed"
                        : "No recent evaluation"
                    }
                    value={result ? "Complete" : "Pending"}
                    color="green-icon"
                  />

                  <div className="quick-tip">
                    <Sparkles size={19} />
                    <div>
                      <strong>Recruitment made smarter</strong>
                      <p>
                        Let AI analyze resumes against job requirements
                        and generate candidate insights.
                      </p>
                    </div>
                  </div>
                </div>
              </section>

              {result && (
                <ResultsPanel
                  result={result}
                  evaluation={evaluation}
                  matchScore={matchScore}
                />
              )}

              <section className="panel recent-panel">
                <div className="section-heading">
                  <div>
                    <h3>Recent Candidates</h3>
                    <p>
                      Latest candidate profiles in your database.
                    </p>
                  </div>

                  <button
                    className="text-button"
                    onClick={() => navigate("Candidates")}
                  >
                    View all <ChevronRight size={16} />
                  </button>
                </div>

                <CandidateTable
                  candidates={candidates.slice(0, 5)}
                />
              </section>
            </>
          )}

          {/* CANDIDATES */}

          {activePage === "Candidates" && (
            <section className="panel directory-panel">
              <div className="section-heading">
                <div>
                  <span className="eyebrow">TALENT DATABASE</span>
                  <h3>Candidate Directory</h3>
                  <p>
                    Explore candidate profiles stored in your database.
                  </p>
                </div>

                <span className="count-pill">
                  {candidates.length} Candidates
                </span>
              </div>

              <SearchBar
                value={search}
                onChange={setSearch}
              />

              <CandidateTable candidates={filteredCandidates} />
            </section>
          )}

          {/* JOBS */}

          {activePage === "Jobs" && (
            <section className="panel directory-panel">
              <div className="section-heading">
                <div>
                  <span className="eyebrow">HIRING PIPELINE</span>
                  <h3>Job Directory</h3>
                  <p>
                    Review job positions available for AI matching.
                  </p>
                </div>

                <span className="count-pill">
                  {jobs.length} Jobs
                </span>
              </div>

              <SearchBar
                value={search}
                onChange={setSearch}
              />

              {filteredJobs.length === 0 ? (
                <EmptyState message="No job positions found." />
              ) : (
                <div className="job-grid">
                  {filteredJobs.map((job) => (
                    <div className="job-card" key={job.id}>
                      <div className="job-card-top">
                        <div className="job-icon">
                          <BriefcaseBusiness size={22} />
                        </div>
                        <span className="job-id">
                          JOB #{job.id}
                        </span>
                      </div>

                      <h4>{job.title}</h4>
                      <p>
                        {job.department || "Department not specified"}
                      </p>

                      <div className="job-meta">
                        <span>
                          {job.experience_level ||
                            "Experience not specified"}
                        </span>
                      </div>

                      <button
                        className="text-button"
                        onClick={() => {
                          setJobId(String(job.id));
                          navigate("AI Recruitment");
                        }}
                      >
                        Match a resume <ArrowUpRight size={16} />
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </section>
          )}

          {/* AGENT 1: AI RECRUITMENT */}

          {activePage === "AI Recruitment" && (
            <>
              <section className="welcome-section">
                <div>
                  <span className="eyebrow">
                    INTELLIGENT SCREENING
                  </span>
                  <h2>AI Recruitment Engine</h2>
                  <p>
                    Analyze candidate resumes, evaluate job compatibility,
                    and generate interview email drafts.
                  </p>
                </div>
              </section>

              <div className="panel recruitment-panel standalone-panel">
                <div className="panel-heading">
                  <div>
                    <h3>Start a recruitment workflow</h3>
                    <p>
                      Upload a PDF resume and select the target job.
                    </p>
                  </div>

                  <div className="panel-icon purple-icon">
                    <Sparkles size={23} />
                  </div>
                </div>

                <form onSubmit={handleSubmit}>
                  <label className="field-label">
                    Candidate Resume
                  </label>

                  <ResumeUpload
                    file={file}
                    setFile={setFile}
                  />

                  <label className="field-label job-label">
                    Target Job
                  </label>

                  <JobSelect
                    jobs={jobs}
                    value={jobId}
                    onChange={setJobId}
                  />

                  <button
                    type="submit"
                    className="primary-button run-button"
                    disabled={loading}
                  >
                    {loading ? (
                      <>
                        <LoaderCircle
                          className="spin"
                          size={18}
                        />
                        Analyzing Candidate...
                      </>
                    ) : (
                      <>
                        <BrainCircuit size={18} />
                        Start AI Analysis
                      </>
                    )}
                  </button>
                </form>
              </div>

              {result && (
                <ResultsPanel
                  result={result}
                  evaluation={evaluation}
                  matchScore={matchScore}
                />
              )}
            </>
          )}

          {/* AGENT 2: RECRUITMENT COPILOT */}

          {activePage === "Recruitment Copilot" && (
            <>
              <section className="welcome-section">
                <div>
                  <span className="eyebrow">
                    AI RECRUITMENT ASSISTANT
                  </span>
                  <h2>Recruitment Copilot</h2>
                  <p>
                    Find the strongest candidates, prepare interview
                    briefs, and generate personalized email drafts.
                  </p>
                </div>
              </section>

              <section className="panel recruitment-panel standalone-panel">
                <div className="panel-heading">
                  <div>
                    <span className="eyebrow">
                      SHORTLIST AUTOMATION
                    </span>
                    <h3>Build a candidate shortlist</h3>
                    <p>
                      Select a job and let the Copilot analyze your
                      candidate database.
                    </p>
                  </div>

                  <div className="panel-icon purple-icon">
                    <Sparkles size={23} />
                  </div>
                </div>

                <form onSubmit={handleCopilotRun}>
                  <label className="field-label">
                    Select Job Position
                  </label>

                  <select
                    className="form-select"
                    value={copilotJobId}
                    onChange={(e) =>
                      setCopilotJobId(e.target.value)
                    }
                  >
                    <option value="">Choose a job opening</option>

                    {jobs.map((job) => (
                      <option key={job.id} value={job.id}>
                        {job.title} — ID {job.id}
                      </option>
                    ))}
                  </select>

                  <label className="field-label job-label">
                    Number of candidates to shortlist
                  </label>

                  <select
                    className="form-select"
                    value={copilotLimit}
                    onChange={(e) =>
                      setCopilotLimit(Number(e.target.value))
                    }
                  >
                    <option value={1}>Top 1 candidate</option>
                    <option value={2}>Top 2 candidates</option>
                    <option value={3}>Top 3 candidates</option>
                    <option value={5}>Top 5 candidates</option>
                    <option value={10}>Top 10 candidates</option>
                  </select>

                  <button
                    className="primary-button run-button"
                    type="submit"
                    disabled={copilotLoading}
                  >
                    {copilotLoading ? (
                      <>
                        <LoaderCircle
                          className="spin"
                          size={18}
                        />
                        Analyzing Candidates...
                      </>
                    ) : (
                      <>
                        <Sparkles size={18} />
                        Run Recruitment Copilot
                        <ArrowUpRight size={17} />
                      </>
                    )}
                  </button>
                </form>

                <div className="workflow-note">
                  <CheckCircle2 size={16} />
                  Candidate ranking · Interview briefs · Email drafts
                </div>
              </section>

              {copilotResult && (
                <CopilotResults result={copilotResult} />
              )}
            </>
          )}
        </div>

        <footer className="footer">
          <span>© 2026 HireFlow AI</span>
          <span>AI-Powered Multi-Agent Recruitment Platform</span>
        </footer>
      </main>
    </div>
  );
}

/* REUSABLE COMPONENTS */

function StatCard({ icon, label, value, color, description }) {
  return (
    <div className="stat-card">
      <div className={`stat-icon ${color}`}>{icon}</div>
      <span className="stat-label">{label}</span>
      <strong className="stat-value">{value}</strong>
      <span className="stat-description">{description}</span>
    </div>
  );
}

function ActivityRow({
  icon,
  title,
  description,
  value,
  color,
}) {
  return (
    <div className="activity-row">
      <div className={`activity-icon ${color}`}>
        {icon}
      </div>

      <div className="activity-text">
        <strong>{title}</strong>
        <span>{description}</span>
      </div>

      <strong className="activity-value">{value}</strong>
    </div>
  );
}

function ResumeUpload({ file, setFile }) {
  return (
    <label className="upload-area">
      <input
        type="file"
        accept=".pdf,application/pdf"
        onChange={(e) =>
          setFile(e.target.files?.[0] || null)
        }
      />

      <div className="upload-icon">
        {file ? <CheckCircle2 size={23} /> : <Upload size={23} />}
      </div>

      <strong>
        {file ? file.name : "Click to upload your resume"}
      </strong>

      <span>
        {file ? "PDF selected successfully" : "PDF format supported"}
      </span>

      {file && (
        <span className="selected-file">
          <CheckCircle2 size={15} />
          Ready for analysis
        </span>
      )}
    </label>
  );
}

function JobSelect({ jobs, value, onChange }) {
  return (
    <select
      className="form-select"
      value={value}
      onChange={(e) => onChange(e.target.value)}
    >
      <option value="">Choose a job opening</option>

      {jobs.map((job) => (
        <option key={job.id} value={job.id}>
          {job.title} — ID {job.id}
        </option>
      ))}
    </select>
  );
}

function SearchBar({ value, onChange }) {
  return (
    <div className="search-box">
      <Search size={18} />

      <input
        type="text"
        placeholder="Search by name, email, title..."
        value={value}
        onChange={(e) => onChange(e.target.value)}
      />
    </div>
  );
}

function CandidateTable({ candidates }) {
  if (!candidates.length) {
    return (
      <EmptyState message="No candidate profiles available yet." />
    );
  }

  return (
    <div className="table-wrapper">
      <table className="data-table">
        <thead>
          <tr>
            <th>Candidate</th>
            <th>Email</th>
            <th>Experience</th>
            <th>Skills</th>
            <th>Profile ID</th>
          </tr>
        </thead>

        <tbody>
          {candidates.map((candidate) => (
            <tr key={candidate.id}>
              <td>
                <div className="candidate-cell">
                  <div className="candidate-avatar">
                    {(candidate.name || "C")
                      .charAt(0)
                      .toUpperCase()}
                  </div>

                  <strong>
                    {candidate.name || "Unnamed candidate"}
                  </strong>
                </div>
              </td>

              <td>{candidate.email || "—"}</td>
              <td>{candidate.experience || "—"}</td>

              <td>
                <span className="skill-cell">
                  {candidate.skills || "Not specified"}
                </span>
              </td>

              <td>#{candidate.id}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

/* AGENT 1 RESULTS */

function ResultsPanel({ result, evaluation, matchScore }) {
  const strengths = evaluation?.strengths || [];
  const missingSkills = evaluation?.missing_skills || [];
  const recommendation =
    evaluation?.recommendation || "No recommendation available.";
  const emailDraft = result?.email_draft;

  return (
    <section className="panel results-panel">
      <div className="section-heading">
        <div>
          <span className="eyebrow">AI ANALYSIS COMPLETE</span>
          <h3>Recruitment Results</h3>
          <p>
            Candidate evaluation and generated interview draft.
          </p>
        </div>

        <span className="success-pill">
          <CheckCircle2 size={15} /> Completed
        </span>
      </div>

      <div className="result-summary">
        <div>
          <span>Candidate</span>
          <strong>
            {result?.evaluation?.candidate || "Candidate"}
          </strong>
        </div>

        <div>
          <span>Target Job</span>
          <strong>
            {result?.evaluation?.job || "Selected job"}
          </strong>
        </div>

        <div className="score-box">
          <span>Match Score</span>
          <strong>
            {matchScore}
            <small>/100</small>
          </strong>
        </div>
      </div>

      <div className="score-track">
        <div
          className="score-fill"
          style={{
            width: `${Math.min(100, Math.max(0, matchScore))}%`,
          }}
        />
      </div>

      <div className="evaluation-grid">
        <div className="evaluation-card">
          <div className="evaluation-title">
            <CheckCircle2 size={19} />
            <h4>Candidate Strengths</h4>
          </div>

          {strengths.length ? (
            <ul className="result-list">
              {strengths.map((item, index) => (
                <li key={index}>{item}</li>
              ))}
            </ul>
          ) : (
            <p className="muted-text">
              No strengths returned.
            </p>
          )}
        </div>

        <div className="evaluation-card">
          <div className="evaluation-title missing-title">
            <AlertCircle size={19} />
            <h4>Missing Skills</h4>
          </div>

          {missingSkills.length ? (
            <ul className="result-list">
              {missingSkills.map((item, index) => (
                <li key={index}>{item}</li>
              ))}
            </ul>
          ) : (
            <p className="muted-text">
              No missing skills returned.
            </p>
          )}
        </div>
      </div>

      <div className="recommendation-box">
        <div className="evaluation-title">
          <Target size={19} />
          <h4>AI Recommendation</h4>
        </div>

        <p>{recommendation}</p>
      </div>

      {emailDraft && (
        <div className="email-draft">
          <div className="evaluation-title">
            <Mail size={19} />
            <h4>Interview Email Draft</h4>
          </div>

          <div className="email-subject">
            <span>Subject</span>
            <strong>
              {emailDraft.subject || "Interview invitation"}
            </strong>
          </div>

          <pre>
            {emailDraft.body || "No email body returned."}
          </pre>
        </div>
      )}
    </section>
  );
}

/* AGENT 2 RESULTS */

function CopilotResults({ result }) {
  const items = Array.isArray(result?.results)
    ? result.results
    : [];

  return (
    <section className="panel results-panel copilot-results">
      <div className="section-heading">
        <div>
          <span className="eyebrow">COPILOT RUN COMPLETE</span>
          <h3>Shortlist Results</h3>
          <p>
            {result?.message ||
              "Candidate workflows have been processed."}
          </p>
        </div>

        <span className="success-pill">
          <CheckCircle2 size={15} />
          {result?.completed ?? 0} Completed
        </span>
      </div>

      <div className="result-summary">
        <div>
          <span>Target Job</span>
          <strong>{result?.job?.title || "Selected job"}</strong>
        </div>

        <div>
          <span>Candidates Analyzed</span>
          <strong>
            {result?.total_candidates_analyzed ?? 0}
          </strong>
        </div>

        <div>
          <span>Shortlisted</span>
          <strong>
            {result?.shortlisted ?? items.length}
          </strong>
        </div>
      </div>

      {items.length === 0 ? (
        <EmptyState message="No candidates were shortlisted for this job." />
      ) : (
        items.map((item, index) => {
          const brief = item.interview_brief || {};
          const draft = item.email_draft || {};

          const questions = Array.isArray(
            brief.interview_questions
          )
            ? brief.interview_questions
            : [];

          const strengths = Array.isArray(brief.strengths)
            ? brief.strengths
            : [];

          const gaps = Array.isArray(brief.skill_gaps)
            ? brief.skill_gaps
            : [];

          return (
            <article
              className="copilot-candidate"
              key={
                item.candidate_id ??
                item.candidate ??
                item.rank ??
                index
              }
            >
              <div className="copilot-candidate-heading">
                <div>
                  <span className="eyebrow">
                    RANK #{item.rank ?? index + 1}
                  </span>

                  <h3>{item.candidate || "Candidate"}</h3>

                  <p>
                    {item.email || "Email not available"}
                  </p>
                </div>

                <div className="copilot-score">
                  <strong>
                    {Number(item.match_score ?? 0).toFixed(1)}%
                  </strong>
                  <span>Match score</span>
                </div>
              </div>

              {!item.success && (
                <div className="alert-error copilot-inline-error">
                  <AlertCircle size={17} />
                  <span>
                    {item.message ||
                      draft.message ||
                      "This candidate workflow did not complete."}
                  </span>
                </div>
              )}

              {item.ranking_basis && (
                <p className="muted-text copilot-basis">
                  Ranking basis: {item.ranking_basis}
                </p>
              )}

              <div className="copilot-detail-grid">
                <div>
                  <h4>Matching Skills</h4>

                  {item.matching_skills?.length ? (
                    <ul className="result-list">
                      {item.matching_skills.map((skill, i) => (
                        <li key={i}>{skill}</li>
                      ))}
                    </ul>
                  ) : (
                    <p className="muted-text">
                      No matching skills listed.
                    </p>
                  )}
                </div>

                <div>
                  <h4>Skill Gaps</h4>

                  {item.missing_skills?.length ? (
                    <ul className="result-list">
                      {item.missing_skills.map((skill, i) => (
                        <li key={i}>{skill}</li>
                      ))}
                    </ul>
                  ) : (
                    <p className="muted-text">
                      No skill gaps listed.
                    </p>
                  )}
                </div>
              </div>

              {brief.profile_summary && (
                <div className="copilot-section">
                  <h4>Interview Brief</h4>
                  <p>{brief.profile_summary}</p>

                  {brief.recommendation && (
                    <p>
                      <strong>Recommendation:</strong>{" "}
                      {brief.recommendation}
                    </p>
                  )}
                </div>
              )}

              {strengths.length > 0 && (
                <div className="copilot-section">
                  <h4>Strengths to Explore</h4>

                  <ul className="result-list">
                    {strengths.map((strength, i) => (
                      <li key={i}>{strength}</li>
                    ))}
                  </ul>
                </div>
              )}

              {gaps.length > 0 && (
                <div className="copilot-section">
                  <h4>Areas to Validate</h4>

                  <ul className="result-list">
                    {gaps.map((gap, i) => (
                      <li key={i}>{gap}</li>
                    ))}
                  </ul>
                </div>
              )}

              {questions.length > 0 && (
                <div className="copilot-section">
                  <h4>Suggested Interview Questions</h4>

                  <ol className="result-list">
                    {questions.map((entry, i) => (
                      <li key={i}>
                        <strong>
                          {typeof entry === "string"
                            ? entry
                            : entry.question}
                        </strong>

                        {typeof entry !== "string" &&
                          entry.purpose && (
                            <span className="question-purpose">
                              {" "}
                              — {entry.purpose}
                            </span>
                          )}
                      </li>
                    ))}
                  </ol>
                </div>
              )}

              {draft?.success && (
                <div className="email-draft">
                  <div className="evaluation-title">
                    <Mail size={19} />
                    <h4>
                      Interview Email Draft — Saved for Review
                    </h4>
                  </div>

                  <div className="email-subject">
                    <span>Subject</span>
                    <strong>
                      {draft.subject || "Interview invitation"}
                    </strong>
                  </div>

                  <pre>
                    {draft.body || "No email body returned."}
                  </pre>
                </div>
              )}
            </article>
          );
        })
      )}

      <p className="muted-text copilot-disclaimer">
        Match scores are based on skill overlap and, when available,
        saved evaluation scores. Email drafts are saved for recruiter
        review and are not sent automatically.
      </p>
    </section>
  );
}

function EmptyState({ message }) {
  return (
    <div className="empty-state">
      <FileText size={25} />
      <p>{message}</p>
    </div>
  );
}

export default App;
