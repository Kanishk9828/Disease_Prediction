import axios from "axios";

// In development, package.json proxies /api to `uvicorn deploy.server:app --port 8000`
const api = axios.create({ baseURL: "/api" });

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// An expired login turns the visitor back into a guest
api.interceptors.response.use(undefined, (err) => {
  if (err.response?.status === 401 && localStorage.getItem("token")) {
    localStorage.removeItem("token");
    window.dispatchEvent(new Event("signed-out"));
  }
  throw err;
});

export const messageOf = (err, fallback) => {
  const detail = err?.response?.data?.detail;
  return typeof detail === "string" ? detail : detail?.[0]?.msg || fallback;
};

export const signupUser = (username, password) => api.post("/signup", { username, password }).then((r) => r.data);
export const loginUser = (username, password) => api.post("/login", new URLSearchParams({ username, password })).then((r) => r.data);
export const predictDisease = (symptoms) => api.post("/predict", { symptoms }).then((r) => r.data);
export const getHistory = () => api.get("/my-history").then((r) => r.data.history);
export const deleteHistory = (id) => api.delete(`/my-history/${id}`);
export const checkDrugInteractions = (drugs) => api.post("/check-interactions", { drugs }).then((r) => r.data.pairs);
export const ask = (query) => api.post("/chat", { query }).then((r) => r.data.reply);
