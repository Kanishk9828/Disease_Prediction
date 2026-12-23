// import axios from "axios";

// const API_BASE = process.env.REACT_APP_API_BASE;
// export const AUTH_API = "http://localhost:8002";  // adjust if needed


// export const loginUser = async (credentials) => {
//     const res = await axios.post(`${AUTH_API}/login`, credentials, {
//       headers: { "Content-Type": "application/x-www-form-urlencoded" },
//     });
//     return res.data;
// };

// export const signupUser = async (userData) => {
//   const res = await axios.post("http://localhost:8002/signup", userData, {
//     headers: { "Content-Type": "application/json" }
//   });
//   return res.data;
// };


// const BASE_URL = "http://localhost:8000";

// export const predictDisease = async (token, symptoms) => {
//   const res = await axios.post(
//     `${BASE_URL}/predict`,
//     { symptoms },
//     {
//       headers: {
//         Authorization: `Bearer ${token}`,
//         "Content-Type": "application/json",
//       },
//     }
//   );
//   return res.data;
// };
  

// export const getHistory = async (token) => {
//   const res = await axios.get(`${API_BASE}/my-history`, {
//     headers: { Authorization: `Bearer ${token}` },
//   });
//   return res.data;
// };

// export const getSymptoms = async () => {
//   const res = await axios.get("http://localhost:8000/symptoms");
//   return res.data;
// };
  
import axios from "axios";

// one address (under /api) when a single server hosts everything, separate ports in development
export const at = (port, path) => (process.env.REACT_APP_SAME_ORIGIN ? `/api${path}` : `http://localhost:${port}${path}`);

export const signupUser = async ({ username, password }) => {
  const response = await axios.post(at(8002, "/signup"), {
    username,
    password,
  }, {
    headers: {
      "Content-Type": "application/json"
    }
  });
  return response.data;
};


export const loginUser = async (form) => {
  const res = await axios.post(at(8002, "/login"), form, {
    headers: {
      "Content-Type": "application/x-www-form-urlencoded"
    }
  });
  return res.data;
};


export const getSymptoms = async () => {
  const res = await axios.get(at(8000, "/symptoms"));
  return res.data.symptoms;
};
// export const getHistory = async (token) => {
//   if (!token) return { history: [] }; // Prevent request
//   const res = await axios.get("http://localhost:8000/my-history", {
//     headers: { Authorization: `Bearer ${token}` },
//   });
//   return res.data;
// };


export const getHistory = async (token) => {
  const res = await axios.get(at(8000, "/my-history"), {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
  return res.data;
};

// ✅ Corrected export
export const predictDisease = async (token, symptoms) => {
  const res = await axios.post(
    at(8000, "/predict"),
    { symptoms },
    {
      headers: {
        Authorization: `Bearer ${token}`, // ✅ this is required
      },
    }
  );
  return res.data;
};

export const checkDrugInteractions = async (drugList) => {
  const res = await axios.post(at(8003, "/check-interactions"), {
    drugs: drugList,
  });
  return res.data;
};


