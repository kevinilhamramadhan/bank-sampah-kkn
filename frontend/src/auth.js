import { reactive } from "vue";

const kosong = { accessToken: null, refreshToken: null, role: null, nama: null };
const tersimpan = JSON.parse(localStorage.getItem("auth") || "null");

export const auth = reactive({ ...kosong, ...tersimpan });

export function setAuth(data) {
  auth.accessToken = data.access_token;
  auth.refreshToken = data.refresh_token;
  auth.role = data.role;
  auth.nama = data.nama;
  localStorage.setItem("auth", JSON.stringify(auth));
}

export function logout() {
  const keOps = auth.role === "ops";
  Object.assign(auth, kosong);
  localStorage.removeItem("auth");
  window.location.href = keOps ? "/ops/login" : "/login";
}
