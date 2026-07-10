<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import api, { errMsg } from "../../api";
import AuthShell from "../../components/AuthShell.vue";

const router = useRouter();
const step = ref(1);
const email = ref("");
const kode = ref("");
const passwordBaru = ref("");
const error = ref("");
const info = ref("");
const loading = ref(false);

async function kirimKode() {
  error.value = "";
  loading.value = true;
  try {
    const { data } = await api.post("/auth/forgot-password", { email: email.value });
    info.value = data.message;
    step.value = 2;
  } catch (e) {
    error.value = errMsg(e);
  } finally {
    loading.value = false;
  }
}

async function reset() {
  error.value = "";
  loading.value = true;
  try {
    await api.post("/auth/reset-password", {
      email: email.value,
      kode_otp: kode.value,
      password_baru: passwordBaru.value,
    });
    router.push("/login");
  } catch (e) {
    error.value = errMsg(e);
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <AuthShell title="Lupa Password" subtitle="Reset lewat kode yang dikirim ke email">
    <form v-if="step === 1" @submit.prevent="kirimKode" class="space-y-3">
      <input v-model="email" type="email" required placeholder="Email terdaftar"
        class="w-full rounded-lg border border-gray-300 px-3 py-2.5 focus:outline-none focus:ring-2 focus:ring-emerald-500" />
      <p v-if="error" class="text-sm text-red-600">{{ error }}</p>
      <button :disabled="loading"
        class="w-full bg-emerald-600 text-white font-semibold rounded-lg py-2.5 disabled:opacity-50">
        {{ loading ? "Mengirim..." : "Kirim Kode Reset" }}
      </button>
    </form>

    <form v-else @submit.prevent="reset" class="space-y-3">
      <p class="text-sm text-emerald-700">{{ info }}</p>
      <input v-model="kode" required minlength="6" maxlength="6" inputmode="numeric" placeholder="Kode 6 digit"
        class="w-full rounded-lg border border-gray-300 px-3 py-2.5 text-center text-xl tracking-widest focus:outline-none focus:ring-2 focus:ring-emerald-500" />
      <input v-model="passwordBaru" type="password" required minlength="6" placeholder="Password baru (min. 6)"
        class="w-full rounded-lg border border-gray-300 px-3 py-2.5 focus:outline-none focus:ring-2 focus:ring-emerald-500" />
      <p v-if="error" class="text-sm text-red-600">{{ error }}</p>
      <button :disabled="loading"
        class="w-full bg-emerald-600 text-white font-semibold rounded-lg py-2.5 disabled:opacity-50">
        {{ loading ? "Menyimpan..." : "Ganti Password" }}
      </button>
    </form>
    <template #footer>
      <router-link to="/login" class="text-emerald-700 font-semibold">Kembali ke login</router-link>
    </template>
  </AuthShell>
</template>
