<script setup>
import { onBeforeUnmount, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import api, { errMsg } from "../../api";
import { setAuth } from "../../auth";
import AuthShell from "../../components/AuthShell.vue";

const route = useRoute();
const router = useRouter();
const email = ref(route.query.email || "");
const kode = ref("");
const error = ref("");
const info = ref("");
const loading = ref(false);
const cooldown = ref(60);

let timer = setInterval(() => {
  if (cooldown.value > 0) cooldown.value--;
}, 1000);
onBeforeUnmount(() => clearInterval(timer));

async function submit() {
  error.value = "";
  loading.value = true;
  try {
    const { data } = await api.post("/auth/verify-otp", {
      email: email.value,
      kode_otp: kode.value,
    });
    setAuth(data);
    router.push("/dashboard");
  } catch (e) {
    error.value = errMsg(e);
  } finally {
    loading.value = false;
  }
}

async function resend() {
  error.value = "";
  info.value = "";
  try {
    const { data } = await api.post("/auth/resend-otp", { email: email.value });
    info.value = data.message;
    cooldown.value = 60;
  } catch (e) {
    error.value = errMsg(e);
  }
}
</script>

<template>
  <AuthShell title="Verifikasi Email" :subtitle="`Kode OTP dikirim ke ${email}`">
    <form @submit.prevent="submit" class="space-y-3">
      <input v-model="kode" required minlength="6" maxlength="6" inputmode="numeric" autocomplete="one-time-code"
        placeholder="Kode 6 digit"
        class="w-full rounded-lg border border-gray-300 px-3 py-2.5 text-center text-2xl tracking-[0.5em] focus:outline-none focus:ring-2 focus:ring-emerald-500" />
      <p v-if="error" class="text-sm text-red-600">{{ error }}</p>
      <p v-if="info" class="text-sm text-emerald-700">{{ info }}</p>
      <button :disabled="loading"
        class="w-full bg-emerald-600 text-white font-semibold rounded-lg py-2.5 active:bg-emerald-700 disabled:opacity-50">
        {{ loading ? "Memeriksa..." : "Verifikasi" }}
      </button>
      <button type="button" :disabled="cooldown > 0" @click="resend"
        class="w-full border border-emerald-600 text-emerald-700 font-semibold rounded-lg py-2.5 disabled:opacity-40">
        {{ cooldown > 0 ? `Kirim ulang (${cooldown}d)` : "Kirim ulang kode" }}
      </button>
    </form>
    <template #footer>
      Kode berlaku 5 menit, maksimal 3x percobaan.
    </template>
  </AuthShell>
</template>
