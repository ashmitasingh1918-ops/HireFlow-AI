import axios from "axios";

const rawApiUrl =
  import.meta.env.VITE_API_URL ||
  (import.meta.env.DEV ? "http://127.0.0.1:8000" : "");

if (!rawApiUrl && import.meta.env.PROD) {
  console.warn(
    "VITE_API_URL is not set. Configure VITE_API_URL to point to the deployed backend API."
  );
}

const API_BASE_URL = rawApiUrl.replace(/\/+$/, "");

const api = axios.create({
  baseURL: API_BASE_URL,
});

export const getCandidates = () => api.get("/api/candidates");

export const getJobs = () => api.get("/api/jobs");

export const uploadResume = (file) => {
  const formData = new FormData();
  formData.append("file", file);

  return api.post("/api/resume/analyze", formData);
};

export const bulkUploadResumes = (files) => {
  const formData = new FormData();
  files.forEach((file) => {
    formData.append("files", file);
  });

  return api.post("/api/candidates/bulk-upload", formData);
};

export const runRecruitment = (file, jobId) => {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("job_id", jobId);

  return api.post("/api/recruitment/run", formData);
};
export const managerRequest = (userRequest) => {
  return api.post("/api/manager/request", {
    user_request: userRequest,
  });
};
export const runCopilot = (jobId, limit = 3) => {
  return api.post("/api/copilot/run", null, {
    params: {
      job_id: jobId,
      limit: limit,
    },
  });
};