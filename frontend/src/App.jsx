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
  bulkUploadResumes,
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
  const [copilotJobId, setCopilotJobId] = useState("");
  const [copilotLimit, setCopilotLimit] = useState(3);
  const [copilotResult, setCopilotResult] = useState(null);
  const [copilotLoading, setCopilotLoading] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [managerInput, setManagerInput] = useState("");
  const [managerLoading, setManagerLoading] = useState(false);
  const [managerMessage, setManagerMessage] = useState("");
  const [showAddJob, setShowAddJob] = useState(false);
  const [jobForm, setJobForm] = useState({
    title: "",
    department: "",
    experience_level: "",
    location: "",
    required_skills: "",
    job_description: "",
    qualifications: "",
  });
  const [creatingJob, setCreatingJob] = useState(false);
  const [bulkFiles, setBulkFiles] = useState([]);
  const [bulkLoading, setBulkLoading] = useState(false);
  const [bulkResult, setBulkResult] = useState(null);
  const [bulkInputKey, setBulkInputKey] = useState(0);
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
      setError("Unable to connect to the backend. Make sure the API server is running.");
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

    if (file.type !== "application/pdf" && !file.name.toLowerCase().endsWith(".pdf")) {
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
        err.response?.data?.detail || "Recruitment workflow failed. Please try again."
      );
    } finally {
      setLoading(false);
    }
  }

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
    setError(
      err.response?.data?.detail || "Manager Agent request failed."
    );
  } finally {
    setManagerLoading(false);
  }
}
async function handleCreateJob(e) {
  e.preventDefault();

  if (
    !jobForm.title.trim() ||
    !jobForm.department.trim() ||
    !jobForm.experience_level.trim() ||
    !jobForm.required_skills.trim() ||
    !jobForm.job_description.trim()
  ) {
    setError("Please complete the job title, department, experience, required skills, and job description.");
    return;
  }

  setCreatingJob(true);
  setError("");
  setManagerMessage("");

  const instruction = [
    "Create and save a new job opening with these exact requirements:",
    `Job title: ${jobForm.title.trim()}`,
    `Department: ${jobForm.department.trim()}`,
    `Experience level: ${jobForm.experience_level.trim()}`,
    `Location: ${jobForm.location.trim() || "Not specified"}`,
    `Required skills: ${jobForm.required_skills.trim()}`,
    `Job description: ${jobForm.job_description.trim()}`,
    `Preferred qualifications: ${jobForm.qualifications.trim() || "Not specified"}`,
    "Save this as a job record. Do not register a candidate.",
  ].join("\n");

  try {
    const response = await managerRequest(instruction);
    setManagerMessage(response.data.message || "Job creation request completed.");
    setJobForm({
      title: "",
      department: "",
      experience_level: "",
      location: "",
      required_skills: "",
      job_description: "",
      qualifications: "",
    });
    setShowAddJob(false);
    await loadData();
  } catch (err) {
    console.error(err);
    setError(err.response?.data?.detail || "Unable to create the job. Please check the requirements and try again.");
  } finally {
    setCreatingJob(false);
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

function handleBulkFileChange(e) {
  const selected = Array.from(e.target.files || []);
  setBulkFiles(selected);
  setError("");
}

function handleRemoveBulkFile(indexToRemove) {
  setBulkFiles((prev) => prev.filter((_, idx) => idx !== indexToRemove));
}

function handleClearBulkFiles() {
  setBulkFiles([]);
  setBulkInputKey((prev) => prev + 1);
}

async function handleBulkUpload(e) {
  e.preventDefault();

  if (!bulkFiles.length) {
    setError("Please select at least one PDF resume to upload.");
    return;
  }

  setBulkLoading(true);
  setError("");
  setBulkResult(null);

  try {
    const response = await bulkUploadResumes(bulkFiles);
    setBulkResult(response.data);
    setBulkFiles([]);
    setBulkInputKey((prev) => prev + 1);
    await loadData();
  } catch (err) {
    console.error(err);
    setError(
      err.response?.data?.detail ||
      "Bulk resume upload failed. Please try again."
    );
  } finally {
    setBulkLoading(false);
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
            <h2>HireFlow<span>AI</span></h2>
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
            <p>Find better candidates with intelligent resume analysis.</p>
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
              <div className="breadcrumb">Workspace / {activePage}</div>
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
          {showAddJob && (
            <div
              role="presentation"
              onMouseDown={(event) => {
                if (event.target === event.currentTarget && !creatingJob) setShowAddJob(false);
              }}
              style={{
                position: "fixed",
                inset: 0,
                zIndex: 1000,
                background: "rgba(15, 23, 42, 0.48)",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                padding: "20px",
                overflowY: "auto",
              }}
            >
              <section
                className="panel"
                role="dialog"
                aria-modal="true"
                aria-labelledby="add-job-title"
                style={{ width: "min(760px, 100%)", maxHeight: "90vh", overflowY: "auto", margin: "auto", padding: "28px" }}
              >
                <div className="section-heading" style={{ marginBottom: "22px" }}>
                  <div>
                    <span className="eyebrow">NEW OPENING</span>
                    <h3 id="add-job-title">Add a Job</h3>
                    <p>Enter the role details and requirements for AI candidate matching.</p>
                  </div>
                  <button
                    type="button"
                    className="icon-button"
                    aria-label="Close add job form"
                    onClick={() => !creatingJob && setShowAddJob(false)}
                    disabled={creatingJob}
                  >
                    <X size={19} />
                  </button>
                </div>

                <form onSubmit={handleCreateJob}>
                  <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))", gap: "16px" }}>
                    <div>
                      <label className="field-label" htmlFor="new-job-title">Job Title *</label>
                      <input id="new-job-title" className="form-select" value={jobForm.title} onChange={(e) => setJobForm({ ...jobForm, title: e.target.value })} placeholder="e.g. Python Developer" required />
                    </div>
                    <div>
                      <label className="field-label" htmlFor="new-job-department">Department *</label>
                      <input id="new-job-department" className="form-select" value={jobForm.department} onChange={(e) => setJobForm({ ...jobForm, department: e.target.value })} placeholder="e.g. Engineering" required />
                    </div>
                    <div>
                      <label className="field-label" htmlFor="new-job-experience">Experience Level *</label>
                      <select id="new-job-experience" className="form-select" value={jobForm.experience_level} onChange={(e) => setJobForm({ ...jobForm, experience_level: e.target.value })} required>
                        <option value="">Select experience level</option>
                        <option value="Fresher">Fresher</option>
                        <option value="Entry Level">Entry Level</option>
                        <option value="Junior">Junior</option>
                        <option value="Mid">Mid</option>
                        <option value="Senior">Senior</option>
                        <option value="2 years">2 years</option>
                        <option value="3-5 years">3-5 years</option>
                        <option value="5+ years">5+ years</option>
                      </select>
                    </div>
                    <div>
                      <label className="field-label" htmlFor="new-job-location">Location</label>
                      <input id="new-job-location" className="form-select" value={jobForm.location} onChange={(e) => setJobForm({ ...jobForm, location: e.target.value })} placeholder="e.g. Remote / Delhi" />
                    </div>
                  </div>

                  <div style={{ marginTop: "16px" }}>
                    <label className="field-label" htmlFor="new-job-skills">Required Skills *</label>
                    <textarea id="new-job-skills" className="manager-input" rows={3} value={jobForm.required_skills} onChange={(e) => setJobForm({ ...jobForm, required_skills: e.target.value })} placeholder="e.g. Python, FastAPI, SQL, Git" required />
                  </div>
                  <div style={{ marginTop: "16px" }}>
                    <label className="field-label" htmlFor="new-job-description">Job Description & Responsibilities *</label>
                    <textarea id="new-job-description" className="manager-input" rows={4} value={jobForm.job_description} onChange={(e) => setJobForm({ ...jobForm, job_description: e.target.value })} placeholder="Describe the role, day-to-day responsibilities, and expected outcomes..." required />
                  </div>
                  <div style={{ marginTop: "16px" }}>
                    <label className="field-label" htmlFor="new-job-qualifications">Preferred Qualifications (Optional)</label>
                    <textarea id="new-job-qualifications" className="manager-input" rows={2} value={jobForm.qualifications} onChange={(e) => setJobForm({ ...jobForm, qualifications: e.target.value })} placeholder="Education, certifications, preferred experience, or additional skills..." />
                  </div>

                  <div style={{ display: "flex", justifyContent: "flex-end", gap: "12px", marginTop: "24px", flexWrap: "wrap" }}>
                    <button type="button" className="text-button" onClick={() => setShowAddJob(false)} disabled={creatingJob}>Cancel</button>
                    <button type="submit" className="primary-button" disabled={creatingJob}>
                      {creatingJob ? <><LoaderCircle className="spin" size={17} /> Creating Job...</> : <><CheckCircle2 size={17} /> Create Job</>}
                    </button>
                  </div>
                </form>
              </section>
            </div>
          )}

          {error && (
            <div className="alert-error">
              <AlertCircle size={18} />
              <span>{error}</span>
              <button onClick={() => setError("")} aria-label="Dismiss">
                <X size={17} />
              </button>
            </div>
          )}

          {activePage === "Dashboard" && (
            <>
              <section className="welcome-section">
                <div>
                  <span className="eyebrow">RECRUITMENT OVERVIEW</span>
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
              <section className="panel manager-panel">
  <div className="panel-heading">
    <div>
      <span className="eyebrow">AI MANAGEMENT ASSISTANT</span>
      <h3>Create Jobs & Register Candidates</h3>
      <p>Describe what you want. The Manager Agent will handle it.</p>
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

      {managerLoading ? "Processing..." : "Send to Manager Agent"}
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
                      <span className="eyebrow">AUTOMATED WORKFLOW</span>
                      <h3>Run AI Recruitment</h3>
                      <p>Upload a resume and select a job to begin.</p>
                    </div>
                    <div className="panel-icon purple-icon">
                      <BrainCircuit size={22} />
                    </div>
                  </div>

                  <form onSubmit={handleSubmit}>
                    <label className="field-label">
                      Candidate Resume
                    </label>

                    <label className="upload-area">
                      <input
                        type="file"
                        accept=".pdf,application/pdf"
                        onChange={(e) =>
                          setFile(e.target.files?.[0] || null)
                        }
                      />
                      <div className="upload-icon">
                        <Upload size={23} />
                      </div>
                      <strong>
                        {file ? file.name : "Click to upload your resume"}
                      </strong>
                      <span>
                        {file
                          ? "PDF selected successfully"
                          : "PDF format supported"}
                      </span>
                      {file && (
                        <span className="selected-file">
                          <CheckCircle2 size={15} /> Ready for analysis
                        </span>
                      )}
                    </label>

                    <label className="field-label job-label">
                      Select Job Position
                    </label>

                    <select
                      className="form-select"
                      value={jobId}
                      onChange={(e) => setJobId(e.target.value)}
                    >
                      <option value="">Choose a job opening</option>
                      {jobs.map((job) => (
                        <option key={job.id} value={job.id}>
                          {job.title} — ID {job.id}
                        </option>
                      ))}
                    </select>

                    <button
                      className="primary-button run-button"
                      type="submit"
                      disabled={loading}
                    >
                      {loading ? (
                        <>
                          <LoaderCircle className="spin" size={18} />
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
                      <span className="eyebrow">WORKSPACE SUMMARY</span>
                      <h3>Recruitment Activity</h3>
                      <p>Your current platform data.</p>
                    </div>
                  </div>

                  <div className="activity-row">
                    <div className="activity-icon purple-icon">
                      <Users size={19} />
                    </div>
                    <div className="activity-text">
                      <strong>Candidate profiles</strong>
                      <span>Available in your database</span>
                    </div>
                    <strong className="activity-value">
                      {candidates.length}
                    </strong>
                  </div>

                  <div className="activity-row">
                    <div className="activity-icon blue-icon">
                      <BriefcaseBusiness size={19} />
                    </div>
                    <div className="activity-text">
                      <strong>Job openings</strong>
                      <span>Available for matching</span>
                    </div>
                    <strong className="activity-value">
                      {jobs.length}
                    </strong>
                  </div>

                  <div className="activity-row">
                    <div className="activity-icon green-icon">
                      <BrainCircuit size={19} />
                    </div>
                    <div className="activity-text">
                      <strong>Latest AI evaluation</strong>
                      <span>
                        {result ? "Evaluation completed" : "No recent evaluation"}
                      </span>
                    </div>
                    <span className="activity-status">
                      {result ? "Complete" : "Pending"}
                    </span>
                  </div>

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
                    <p>Latest candidate profiles in your database.</p>
                  </div>
                  <button
                    className="text-button"
                    onClick={() => navigate("Candidates")}
                  >
                    View all <ChevronRight size={16} />
                  </button>
                </div>

                <CandidateTable candidates={candidates.slice(0, 5)} />
              </section>
            </>
          )}

          {activePage === "Candidates" && (
            <>
              <section className="panel recruitment-panel">
                <div className="panel-heading">
                  <div>
                    <span className="eyebrow">BULK RESUME INTAKE AGENT</span>
                    <h3>Upload Multiple Resumes</h3>
                    <p>
                      Select multiple PDF resumes at once to extract candidate
                      profiles, skip duplicate emails, and register new
                      candidates into the database.
                    </p>
                  </div>
                  <div className="panel-icon purple-icon">
                    <FileUp size={22} />
                  </div>
                </div>

                <form onSubmit={handleBulkUpload}>
                  <label className="field-label" htmlFor="bulk-resume-input">
                    Candidate Resumes (PDF)
                  </label>

                  <label className="upload-area" htmlFor="bulk-resume-input">
                    <input
                      key={bulkInputKey}
                      id="bulk-resume-input"
                      type="file"
                      accept=".pdf,application/pdf"
                      multiple
                      onChange={handleBulkFileChange}
                      disabled={bulkLoading}
                    />
                    <div className="upload-icon">
                      <Upload size={23} />
                    </div>
                    <strong>
                      {bulkFiles.length
                        ? `${bulkFiles.length} resume file${bulkFiles.length === 1 ? "" : "s"} selected`
                        : "Click to select multiple PDF resumes"}
                    </strong>
                    <span>
                      {bulkFiles.length
                        ? "All selected resumes will be uploaded in a single batch"
                        : "Multiple PDF files supported"}
                    </span>
                    {bulkFiles.length > 0 && (
                      <span className="selected-file">
                        <CheckCircle2 size={15} /> Ready for bulk intake
                      </span>
                    )}
                  </label>

                  {bulkFiles.length > 0 && (
                    <div style={{ marginTop: "14px" }}>
                      <div
                        style={{
                          display: "flex",
                          alignItems: "center",
                          justifyContent: "space-between",
                          marginBottom: "8px",
                        }}
                      >
                        <span className="field-label" style={{ margin: 0 }}>
                          Selected Files ({bulkFiles.length})
                        </span>
                        <button
                          type="button"
                          className="text-button"
                          onClick={handleClearBulkFiles}
                          disabled={bulkLoading}
                        >
                          Clear all
                        </button>
                      </div>
                      <ul
                        className="result-list"
                        style={{
                          listStyle: "none",
                          padding: 0,
                          margin: 0,
                          display: "grid",
                          gap: "8px",
                        }}
                      >
                        {bulkFiles.map((selectedFile, index) => (
                          <li
                            key={`${selectedFile.name}-${selectedFile.size}-${index}`}
                            style={{
                              display: "flex",
                              alignItems: "center",
                              justifyContent: "space-between",
                              gap: "10px",
                              padding: "8px 12px",
                              borderRadius: "10px",
                              background: "#f8fafc",
                              border: "1px solid #e2e8f0",
                            }}
                          >
                            <span
                              style={{
                                display: "flex",
                                alignItems: "center",
                                gap: "8px",
                                minWidth: 0,
                                overflow: "hidden",
                                textOverflow: "ellipsis",
                                whiteSpace: "nowrap",
                              }}
                            >
                              <FileText size={16} />
                              <strong style={{ fontSize: "13px" }}>
                                {selectedFile.name}
                              </strong>
                              <span className="muted-text" style={{ fontSize: "12px" }}>
                                ({Math.max(1, Math.round(selectedFile.size / 1024))} KB)
                              </span>
                            </span>
                            {!bulkLoading && (
                              <button
                                type="button"
                                className="icon-button"
                                aria-label={`Remove ${selectedFile.name}`}
                                onClick={() => handleRemoveBulkFile(index)}
                              >
                                <X size={15} />
                              </button>
                            )}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  <button
                    className="primary-button run-button"
                    type="submit"
                    disabled={bulkLoading || bulkFiles.length === 0}
                  >
                    {bulkLoading ? (
                      <>
                        <LoaderCircle className="spin" size={18} />
                        Processing {bulkFiles.length} Resume{bulkFiles.length === 1 ? "" : "s"}...
                      </>
                    ) : (
                      <>
                        <Upload size={18} />
                        Upload & Register Candidates
                        <ArrowUpRight size={17} />
                      </>
                    )}
                  </button>
                </form>

                <div className="workflow-note">
                  <CheckCircle2 size={16} />
                  PyPDF text extraction · Gemini structured profile intake · Duplicate email check
                </div>
              </section>

              {bulkResult && <BulkIntakeResults result={bulkResult} />}

              <section className="panel directory-panel">
                <div className="section-heading">
                  <div>
                    <span className="eyebrow">TALENT DATABASE</span>
                    <h3>Candidate Directory</h3>
                    <p>Explore candidate profiles stored in your database.</p>
                  </div>
                  <span className="count-pill">
                    {candidates.length} Candidates
                  </span>
                </div>

                <SearchBar value={search} onChange={setSearch} />
                <CandidateTable candidates={filteredCandidates} />
              </section>
            </>
          )}

          {activePage === "Jobs" && (
            <section className="panel directory-panel">
              <div className="section-heading">
                <div>
                  <span className="eyebrow">HIRING PIPELINE</span>
                  <h3>Job Directory</h3>
                  <p>Review job positions available for AI matching.</p>
                </div>
                <div style={{ display: "flex", alignItems: "center", gap: "12px", flexWrap: "wrap" }}>
                  <span className="count-pill">{jobs.length} Jobs</span>
                  <button
                    type="button"
                    className="primary-button"
                    onClick={() => {
                      setError("");
                      setShowAddJob(true);
                    }}
                  >
                    <span style={{ fontSize: "20px", lineHeight: 1 }}>+</span>
                    Add Job
                  </button>
                </div>
              </div>

              <SearchBar value={search} onChange={setSearch} />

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
                        <span className="job-id">JOB #{job.id}</span>
                      </div>
                      <h4>{job.title}</h4>
                      <p>{job.department || "Department not specified"}</p>
                      <div className="job-meta">
                        <span>{job.experience_level || "Experience not specified"}</span>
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

          {activePage === "AI Recruitment" && (
            <>
              <section className="welcome-section">
                <div>
                  <span className="eyebrow">INTELLIGENT SCREENING</span>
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
                    <p>Upload a PDF resume and select the target job.</p>
                  </div>
                  <div className="panel-icon purple-icon">
                    <Sparkles size={23} />
                  </div>
                </div>

                <form onSubmit={handleSubmit}>
                  <label className="field-label">Candidate Resume</label>
                  <label className="upload-area">
                    <input
                      type="file"
                      accept=".pdf,application/pdf"
                      onChange={(e) =>
                        setFile(e.target.files?.[0] || null)
                      }
                    />
                    <div className="upload-icon">
                      <FileUp size={24} />
                    </div>
                    <strong>
                      {file ? file.name : "Choose a candidate PDF"}
                    </strong>
                    <span>Click to browse files</span>
                  </label>

                  <label className="field-label job-label">
                    Target Job
                  </label>
                  <select
                    className="form-select"
                    value={jobId}
                    onChange={(e) => setJobId(e.target.value)}
                  >
                    <option value="">Select a job position</option>
                    {jobs.map((job) => (
                      <option key={job.id} value={job.id}>
                        {job.title} (ID: {job.id})
                      </option>
                    ))}
                  </select>

                  <button
                    type="submit"
                    className="primary-button run-button"
                    disabled={loading}
                  >
                    {loading ? (
                      <>
                        <LoaderCircle className="spin" size={18} />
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

          {activePage === "Recruitment Copilot" && (
            <>
              <section className="welcome-section">
                <div>
                  <span className="eyebrow">RECRUITER WORKFLOW ASSISTANT</span>
                  <h2>Recruitment Copilot</h2>
                  <p>
                    Rank the best-fit candidates, prepare interview briefs, and
                    create personalized email drafts for recruiter approval.
                  </p>
                </div>
              </section>

              <section className="panel recruitment-panel standalone-panel">
                <div className="panel-heading">
                  <div>
                    <h3>Build a shortlist</h3>
                    <p>Select a job and choose how many candidates to shortlist.</p>
                  </div>
                  <div className="panel-icon purple-icon">
                    <Sparkles size={23} />
                  </div>
                </div>

                <form onSubmit={handleCopilotRun}>
                  <label className="field-label" htmlFor="copilot-job">
                    Target Job
                  </label>
                  <select
                    id="copilot-job"
                    className="form-select"
                    value={copilotJobId}
                    onChange={(e) => setCopilotJobId(e.target.value)}
                  >
                    <option value="">Select a job position</option>
                    {jobs.map((job) => (
                      <option key={job.id} value={job.id}>
                        {job.title} (ID: {job.id})
                      </option>
                    ))}
                  </select>

                  <label className="field-label job-label" htmlFor="copilot-limit">
                    Number of candidates
                  </label>
                  <select
                    id="copilot-limit"
                    className="form-select"
                    value={copilotLimit}
                    onChange={(e) => setCopilotLimit(Number(e.target.value))}
                  >
                    {[1, 2, 3, 5, 10].map((count) => (
                      <option key={count} value={count}>
                        Top {count} candidates
                      </option>
                    ))}
                  </select>

                  <button
                    type="submit"
                    className="primary-button run-button"
                    disabled={copilotLoading || jobs.length === 0}
                  >
                    {copilotLoading ? (
                      <>
                        <LoaderCircle className="spin" size={18} />
                        Preparing shortlist...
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
                  Candidate ranking · Interview briefs · Saved email drafts
                </div>
              </section>

              {copilotResult && <CopilotResults result={copilotResult} />}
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
    return <EmptyState message="No candidate profiles available yet." />;
  }

  return (
    <div className="table-wrapper">
      <table className="data-table">
        <thead>
          <tr>
            <th>Candidate</th>
            <th>Email</th>
            <th>Domain</th>
            <th>Level</th>
            <th>Experience</th>
            <th>Skills</th>
            <th>Completeness</th>
            <th>Profile ID</th>
          </tr>
        </thead>
        <tbody>
          {candidates.map((candidate) => (
            <tr key={candidate.id}>
              <td>
                <div className="candidate-cell">
                  <div className="candidate-avatar">
                    {(candidate.name || "C").charAt(0).toUpperCase()}
                  </div>
                  <strong>{candidate.name || "Unnamed candidate"}</strong>
                </div>
              </td>
              <td>{candidate.email || "—"}</td>
              <td>{candidate.primary_domain || "Unknown"}</td>
              <td>{candidate.experience_level || "Unknown"}</td>
              <td>{candidate.experience || "—"}</td>
              <td>
                <span className="skill-cell">
                  {candidate.skills || "Not specified"}
                </span>
              </td>
              <td>
                {candidate.profile_completeness != null
                  ? `${candidate.profile_completeness}%`
                  : "—"}
              </td>
              <td>#{candidate.id}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function BulkIntakeResults({ result }) {
  const summary = result?.summary || {};
  const registered = Array.isArray(result?.registered_candidates)
    ? result.registered_candidates
    : [];
  const duplicates = Array.isArray(result?.duplicates) ? result.duplicates : [];
  const failed = Array.isArray(result?.failed) ? result.failed : [];

  return (
    <section className="panel results-panel">
      <div className="section-heading">
        <div>
          <span className="eyebrow">BULK INTAKE COMPLETE</span>
          <h3>Upload Summary</h3>
          <p>{result?.message || "Bulk resume processing finished."}</p>
        </div>
        <span className="success-pill">
          <CheckCircle2 size={15} /> {summary.registered_count ?? registered.length} Registered
        </span>
      </div>

      <div
        className="result-summary"
        style={{ gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))" }}
      >
        <div>
          <span>Total Uploaded</span>
          <strong>{summary.total_uploaded ?? 0}</strong>
        </div>
        <div>
          <span>Registered</span>
          <strong>{summary.registered_count ?? registered.length}</strong>
        </div>
        <div>
          <span>Duplicates Skipped</span>
          <strong>{summary.duplicate_count ?? duplicates.length}</strong>
        </div>
        <div>
          <span>Failed / Invalid</span>
          <strong>{summary.failed_count ?? failed.length}</strong>
        </div>
      </div>

      {registered.length > 0 && (
        <div className="evaluation-card" style={{ marginTop: "18px" }}>
          <div className="evaluation-title">
            <CheckCircle2 size={19} />
            <h4>Successfully Registered Candidates ({registered.length})</h4>
          </div>
          <ul className="result-list">
            {registered.map((item, idx) => (
              <li key={`${item.candidate_id ?? item.email}-${idx}`}>
                <strong>{item.name}</strong> ({item.email}
                {item.phone ? ` · ${item.phone}` : ""}) —{" "}
                <span className="muted-text">ID #{item.candidate_id} · {item.filename}</span>
                <div className="muted-text" style={{ fontSize: "13px", marginTop: "2px" }}>
                  {[
                    `Domain: ${item.primary_domain || "Unknown"}`,
                    `Level: ${item.experience_level || "Unknown"}`,
                    item.profile_completeness != null
                      ? `Completeness: ${item.profile_completeness}%`
                      : null,
                  ]
                    .filter(Boolean)
                    .join(" · ")}
                </div>
                {item.skills && (
                  <div className="muted-text" style={{ fontSize: "13px", marginTop: "2px" }}>
                    Skills: {item.skills}
                  </div>
                )}
                {(item.education || item.experience || item.qualifications) && (
                  <div className="muted-text" style={{ fontSize: "13px", marginTop: "2px" }}>
                    {[
                      item.education ? `Education: ${item.education}` : null,
                      item.experience ? `Experience: ${item.experience}` : null,
                      item.qualifications ? `Qualifications: ${item.qualifications}` : null,
                    ]
                      .filter(Boolean)
                      .join(" · ")}
                  </div>
                )}
              </li>
            ))}
          </ul>
        </div>
      )}

      {(duplicates.length > 0 || failed.length > 0) && (
        <div className="evaluation-grid" style={{ marginTop: "18px" }}>
          <div className="evaluation-card">
            <div className="evaluation-title">
              <Users size={19} />
              <h4>Duplicate Resumes Skipped ({duplicates.length})</h4>
            </div>
            {duplicates.length ? (
              <ul className="result-list">
                {duplicates.map((item, idx) => (
                  <li key={`${item.filename}-${idx}`}>
                    <strong>{item.filename}</strong>
                    {item.email ? ` (${item.email})` : ""} — {item.message}
                  </li>
                ))}
              </ul>
            ) : (
              <p className="muted-text">No duplicate emails found.</p>
            )}
          </div>

          <div className="evaluation-card">
            <div className="evaluation-title missing-title">
              <AlertCircle size={19} />
              <h4>Failed / Invalid Resumes ({failed.length})</h4>
            </div>
            {failed.length ? (
              <ul className="result-list">
                {failed.map((item, idx) => (
                  <li key={`${item.filename}-${idx}`}>
                    <strong>{item.filename}</strong> — {item.reason}
                  </li>
                ))}
              </ul>
            ) : (
              <p className="muted-text">No failed or invalid files.</p>
            )}
          </div>
        </div>
      )}
    </section>
  );
}

function ResultsPanel({ result, evaluation, matchScore }) {
  const strengths = evaluation?.strengths || [];
  const missingSkills = evaluation?.missing_skills || [];
  const recommendation = evaluation?.recommendation || "No recommendation available.";
  const emailDraft = result?.email_draft;

  return (
    <section className="panel results-panel">
      <div className="section-heading">
        <div>
          <span className="eyebrow">AI ANALYSIS COMPLETE</span>
          <h3>Recruitment Results</h3>
          <p>Candidate evaluation and generated interview draft.</p>
        </div>
        <span className="success-pill">
          <CheckCircle2 size={15} /> Completed
        </span>
      </div>

      <div className="result-summary">
        <div>
          <span>Candidate</span>
          <strong>{result?.evaluation?.candidate || "Candidate"}</strong>
        </div>
        <div>
          <span>Target Job</span>
          <strong>{result?.evaluation?.job || "Selected job"}</strong>
        </div>
        <div className="score-box">
          <span>Match Score</span>
          <strong>{matchScore}<small>/100</small></strong>
        </div>
      </div>

      <div className="score-track">
        <div
          className="score-fill"
          style={{ width: `${Math.min(100, Math.max(0, matchScore))}%` }}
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
            <p className="muted-text">No strengths returned.</p>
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
            <p className="muted-text">No missing skills returned.</p>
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
            <strong>{emailDraft.subject || "Interview invitation"}</strong>
          </div>
          <pre>{emailDraft.body || "No email body returned."}</pre>
        </div>
      )}
    </section>
  );
}

function CopilotResults({ result }) {
  const items = Array.isArray(result?.results) ? result.results : [];

  return (
    <section className="panel results-panel copilot-results">
      <div className="section-heading">
        <div>
          <span className="eyebrow">COPILOT RUN COMPLETE</span>
          <h3>Shortlist Results</h3>
          <p>{result?.message || "Candidate workflows have been processed."}</p>
        </div>
        <span className="success-pill">
          <CheckCircle2 size={15} /> {result?.completed ?? 0} Completed
        </span>
      </div>

      <div className="result-summary">
        <div>
          <span>Target Job</span>
          <strong>{result?.job?.title || "Selected job"}</strong>
        </div>
        <div>
          <span>Candidates Analyzed</span>
          <strong>{result?.total_candidates_analyzed ?? 0}</strong>
        </div>
        <div>
          <span>Shortlisted</span>
          <strong>{result?.shortlisted ?? items.length}</strong>
        </div>
      </div>

      {items.length === 0 ? (
        <EmptyState message="No candidates were shortlisted for this job." />
      ) : (
        items.map((item, index) => {
          const brief = item.interview_brief || {};
          const draft = item.email_draft || {};
          const questions = Array.isArray(brief.interview_questions)
            ? brief.interview_questions
            : [];
          const strengths = Array.isArray(brief.strengths) ? brief.strengths : [];
          const gaps = Array.isArray(brief.skill_gaps) ? brief.skill_gaps : [];

          return (
            <article
              className="copilot-candidate"
              key={item.candidate_id ?? item.candidate ?? item.rank ?? index}
            >
              <div className="copilot-candidate-heading">
                <div>
                  <span className="eyebrow">RANK #{item.rank ?? index + 1}</span>
                  <h3>{item.candidate || "Candidate"}</h3>
                  <p>{item.email || "Email not available"}</p>
                </div>
                <div className="copilot-score">
                  <strong>{Number(item.match_score ?? 0).toFixed(1)}%</strong>
                  <span>Match score</span>
                </div>
              </div>

              {!item.success && (
                <div className="alert-error copilot-inline-error">
                  <AlertCircle size={17} />
                  <span>{item.message || draft.message || "This candidate workflow did not complete."}</span>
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
                      {item.matching_skills.map((skill, i) => <li key={i}>{skill}</li>)}
                    </ul>
                  ) : <p className="muted-text">No matching skills listed.</p>}
                </div>
                <div>
                  <h4>Skill Gaps</h4>
                  {item.missing_skills?.length ? (
                    <ul className="result-list">
                      {item.missing_skills.map((skill, i) => <li key={i}>{skill}</li>)}
                    </ul>
                  ) : <p className="muted-text">No skill gaps listed.</p>}
                </div>
              </div>

              {brief.profile_summary && (
                <div className="copilot-section">
                  <h4>Interview Brief</h4>
                  <p>{brief.profile_summary}</p>
                  {brief.recommendation && <p><strong>Recommendation:</strong> {brief.recommendation}</p>}
                </div>
              )}

              {strengths.length > 0 && (
                <div className="copilot-section">
                  <h4>Strengths to Explore</h4>
                  <ul className="result-list">
                    {strengths.map((strength, i) => <li key={i}>{strength}</li>)}
                  </ul>
                </div>
              )}

              {gaps.length > 0 && (
                <div className="copilot-section">
                  <h4>Areas to Validate</h4>
                  <ul className="result-list">
                    {gaps.map((gap, i) => <li key={i}>{gap}</li>)}
                  </ul>
                </div>
              )}

              {questions.length > 0 && (
                <div className="copilot-section">
                  <h4>Suggested Interview Questions</h4>
                  <ol className="result-list">
                    {questions.map((entry, i) => (
                      <li key={i}>
                        <strong>{typeof entry === "string" ? entry : entry.question}</strong>
                        {typeof entry !== "string" && entry.purpose && (
                          <span className="question-purpose"> — {entry.purpose}</span>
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
                    <h4>Interview Email Draft — Saved for Review</h4>
                  </div>
                  <div className="email-subject">
                    <span>Subject</span>
                    <strong>{draft.subject || "Interview invitation"}</strong>
                  </div>
                  <pre>{draft.body || "No email body returned."}</pre>
                </div>
              )}
            </article>
          );
        })
      )}
      <p className="muted-text copilot-disclaimer">
        Match scores are based on skill overlap and, when available, saved evaluation scores.
        Email drafts are saved for recruiter review and are not sent automatically.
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