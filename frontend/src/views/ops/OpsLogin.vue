<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import api, { errMsg } from "../../api";
import { setAuth } from "../../auth";
import AuthShell from "../../components/AuthShell.vue";

const router = useRouter();
const username = ref("");
const password = ref("");
const error = ref("");
const loading = ref(false);

async function submit() {
  error.value = "";
  loading.value = true;
  try {
    const { data } = await api.post("/auth/ops/login", {
      username: username.value,
      password: password.value,
    });
    setAuth(data);
    router.push("/ops");
  } catch (e) {
    error.value = errMsg(e);
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <AuthShell title="Masuk Petugas" subtitle="Khusus pengelola bank sampah">
    <form @submit.prevent="submit" class="space-y-3">
      <input v-model="username" required placeholder="Username"
        class="w-full rounded-lg border border-gray-300 px-3 py-2.5 focus:outline-none focus:ring-2 focus:ring-emerald-500" />
      <input v-model="password" type="password" required placeholder="Password"
        class="w-full rounded-lg border border-gray-300 px-3 py-2.5 focus:outline-none focus:ring-2 focus:ring-emerald-500" />
      <p v-if="error" class="text-sm text-red-600">{{ error }}</p>
      <button :disabled="loading"
        class="w-full bg-emerald-600 text-white font-semibold rounded-lg py-2.5 disabled:opacity-50">
        {{ loading ? "Memproses..." : "Masuk" }}
      </button>
    </form>
    <template #footer>
      <router-link to="/login" class="text-gray-400 underline">Masuk sebagai warga</router-link>
    </template>
  </AuthShell>
</template>
