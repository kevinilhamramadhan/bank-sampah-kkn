<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import api, { errMsg } from "../../api";
import { setAuth } from "../../auth";
import AuthShell from "../../components/AuthShell.vue";

const router = useRouter();
const email = ref("");
const password = ref("");
const error = ref("");
const loading = ref(false);

async function submit() {
  error.value = "";
  loading.value = true;
  try {
    const { data } = await api.post("/auth/login", {
      email: email.value,
      password: password.value,
    });
    setAuth(data);
    router.push("/dashboard");
  } catch (e) {
    error.value = errMsg(e);
    if (e?.response?.status === 403) {
      router.push({ path: "/verifikasi-otp", query: { email: email.value } });
    }
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <AuthShell title="Masuk Warga" subtitle="Tukar sampahmu jadi poin">
    <form @submit.prevent="submit" class="space-y-3">
      <input v-model="email" type="email" required placeholder="Email"
        class="w-full rounded-lg border border-gray-300 px-3 py-2.5 focus:outline-none focus:ring-2 focus:ring-emerald-500" />
      <input v-model="password" type="password" required placeholder="Password"
        class="w-full rounded-lg border border-gray-300 px-3 py-2.5 focus:outline-none focus:ring-2 focus:ring-emerald-500" />
      <p v-if="error" class="text-sm text-red-600">{{ error }}</p>
      <button :disabled="loading"
        class="w-full bg-emerald-600 text-white font-semibold rounded-lg py-2.5 active:bg-emerald-700 disabled:opacity-50">
        {{ loading ? "Memproses..." : "Masuk" }}
      </button>
      <div class="text-right">
        <router-link to="/lupa-password" class="text-sm text-emerald-700">Lupa password?</router-link>
      </div>
    </form>
    <template #footer>
      Belum punya akun?
      <router-link to="/register" class="text-emerald-700 font-semibold">Daftar</router-link>
      <div class="mt-2">
        <router-link to="/ops/login" class="text-gray-400 underline">Masuk sebagai petugas</router-link>
      </div>
    </template>
  </AuthShell>
</template>
