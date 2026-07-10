import axios from "axios";
import { auth, setAuth, logout } from "./auth";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:8000",
});

api.interceptors.request.use((config) => {
  if (auth.accessToken) config.headers.Authorization = `Bearer ${auth.accessToken}`;
  return config;
});

let refreshing = null;

api.interceptors.response.use(null, async (error) => {
  const { config, response } = error;
  if (response?.status === 401 && auth.refreshToken && !config._retried) {
    config._retried = true;
    try {
      refreshing ??= axios
        .post(`${api.defaults.baseURL}/auth/refresh`, { refresh_token: auth.refreshToken })
        .finally(() => (refreshing = null));
      const { data } = await refreshing;
      setAuth(data);
      return api(config);
    } catch {
      logout();
    }
  }
  throw error;
});

export function errMsg(e) {
  const detail = e?.response?.data?.detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) return detail[0]?.msg || "Data tidak valid";
  return "Terjadi kesalahan. Coba lagi.";
}

export function formatTanggal(iso) {
  return new Date(iso).toLocaleString("id-ID", {
    day: "numeric",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function formatRupiah(n) {
  return "Rp " + Number(n).toLocaleString("id-ID");
}

export default api;
