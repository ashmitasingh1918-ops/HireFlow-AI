import axios from "axios";

const api = axios.create({
  baseURL: "http://127.0.0.1:8000",
});

export const getCandidates = () => api.get("/api/candidates");

export const getJobs = () => api.get("/api/jobs");

export const uploadResume = (file) => {
  const formData = new FormData();
  formData.append("file", file);

  return api.post("/api/resume/analyze", formData);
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