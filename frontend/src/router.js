import { createRouter, createWebHistory } from "vue-router";
import { auth } from "./auth";

const routes = [
  {
    path: "/",
    redirect: () =>
      auth.role === "ops" ? "/ops" : auth.role === "warga" ? "/dashboard" : "/login",
  },
  { path: "/login", component: () => import("./views/warga/Login.vue") },
  { path: "/register", component: () => import("./views/warga/Register.vue") },
  { path: "/verifikasi-otp", component: () => import("./views/warga/VerifyOtp.vue") },
  { path: "/lupa-password", component: () => import("./views/warga/LupaPassword.vue") },
  {
    path: "/dashboard",
    component: () => import("./views/warga/Dashboard.vue"),
    meta: { role: "warga" },
  },
  {
    path: "/scan",
    component: () => import("./views/warga/Scan.vue"),
    meta: { role: "warga" },
  },
  { path: "/ops/login", component: () => import("./views/ops/OpsLogin.vue") },
  {
    path: "/ops",
    component: () => import("./views/ops/OpsLayout.vue"),
    meta: { role: "ops" },
    children: [
      { path: "", redirect: "/ops/setoran" },
      { path: "setoran", component: () => import("./views/ops/Setoran.vue") },
      { path: "jenis-sampah", component: () => import("./views/ops/JenisSampah.vue") },
      { path: "penukaran", component: () => import("./views/ops/Penukaran.vue") },
    ],
  },
  { path: "/:pathMatch(.*)*", redirect: "/" },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

router.beforeEach((to) => {
  if (to.meta.role && auth.role !== to.meta.role) {
    return to.meta.role === "ops" ? "/ops/login" : "/login";
  }
});

export default router;
