<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import api, { errMsg } from "../../api";
import AuthShell from "../../components/AuthShell.vue";

const router = useRouter();
const form = ref({ nama: "", no_hp: "", alamat: "", email: "", password: "" });
const error = ref("");
const loading = ref(false);

async function submit() {
  error.value = "";
  loading.value = true;
  try {
    await api.post("/auth/register", form.value);
    router.push({ path: "/verifikasi-otp", query: { email: form.value.email } });
  } catch (e) {
    error.value = errMsg(e);
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <AuthShell title="Daftar Warga" subtitle="Isi data diri untuk mulai menabung poin">
    <form @submit.prevent="submit" class="space-y-3">
      <input v-model="form.nama" required minlength="2" placeholder="Nama lengkap"
        class="w-full rounded-lg border border-gray-300 px-3 py-2.5 focus:outline-none focus:ring-2 focus:ring-emerald-500" />
      <input v-model="form.no_hp" required minlength="8" placeholder="No. HP (contoh: 0812xxxx)" inputmode="tel"
        class="w-full rounded-lg border border-gray-300 px-3 py-2.5 focus:outline-none focus:ring-2 focus:ring-emerald-500" />
      <input v-model="form.alamat" required minlength="3" placeholder="Alamat / RT-RW"
        class="w-full rounded-lg border border-gray-300 px-3 py-2.5 focus:outline-none focus:ring-2 focus:ring-emerald-500" />
      <input v-model="form.email" type="email" required placeholder="Email aktif"
        class="w-full rounded-lg border border-gray-300 px-3 py-2.5 focus:outline-none focus:ring-2 focus:ring-emerald-500" />
      <input v-model="form.password" type="password" required minlength="6" placeholder="Password (min. 6 karakter)"
        class="w-full rounded-lg border border-gray-300 px-3 py-2.5 focus:outline-none focus:ring-2 focus:ring-emerald-500" />
      <p v-if="error" class="text-sm text-red-600">{{ error }}</p>
      <button :disabled="loading"
        class="w-full bg-emerald-600 text-white font-semibold rounded-lg py-2.5 active:bg-emerald-700 disabled:opacity-50">
        {{ loading ? "Mengirim OTP..." : "Daftar & Kirim OTP" }}
      </button>
    </form>
    <template #footer>
      Sudah punya akun?
      <router-link to="/login" class="text-emerald-700 font-semibold">Masuk</router-link>
    </template>
  </AuthShell>
</template>
