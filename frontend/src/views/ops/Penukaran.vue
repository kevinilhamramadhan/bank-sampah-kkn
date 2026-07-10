<script setup>
import QRCode from "qrcode";
import { computed, nextTick, onBeforeUnmount, ref } from "vue";
import api, { errMsg, formatRupiah } from "../../api";
import CariWarga from "../../components/CariWarga.vue";

const warga = ref(null);
const poin = ref("");
const rupiah = ref("");
const error = ref("");
const loading = ref(false);

// penukaran aktif yang QR-nya sedang tampil
const aktif = ref(null); // {id, qr_token, token_expired_at, status, ...}
const sisaDetik = ref(0);
const qrCanvas = ref(null);
let pollTimer = null;
let countdownTimer = null;

const status = computed(() => aktif.value?.status);

function bersihkanTimer() {
  clearInterval(pollTimer);
  clearInterval(countdownTimer);
}
onBeforeUnmount(bersihkanTimer);

function mulaiTimer() {
  bersihkanTimer();
  const hitung = () => {
    sisaDetik.value = Math.max(
      0,
      Math.floor((new Date(aktif.value.token_expired_at) - Date.now()) / 1000)
    );
  };
  hitung();
  countdownTimer = setInterval(hitung, 1000);

  pollTimer = setInterval(async () => {
    if (!aktif.value || aktif.value.status !== "pending") return;
    try {
      const { data } = await api.get(`/ops/penukaran/${aktif.value.id}/status`);
      aktif.value.status = data.status;
      if (data.status !== "pending") bersihkanTimer();
    } catch {}
  }, 3000);
}

async function buatPenukaran() {
  error.value = "";
  loading.value = true;
  try {
    const { data } = await api.post("/ops/penukaran", {
      warga_id: warga.value.id,
      poin_ditukar: Number(poin.value),
      jumlah_rupiah: rupiah.value === "" ? null : Number(rupiah.value),
    });
    aktif.value = data;
    await nextTick();
    await QRCode.toCanvas(qrCanvas.value, data.qr_token, { width: 300, margin: 2 });
    mulaiTimer();
  } catch (e) {
    error.value = errMsg(e);
  } finally {
    loading.value = false;
  }
}

async function buatUlangQr() {
  // token lama sudah expired; buat permintaan baru dengan nilai yang sama
  await buatPenukaran();
}

function tutup() {
  bersihkanTimer();
  const berhasil = status.value === "confirmed";
  aktif.value = null;
  if (berhasil) {
    warga.value = null;
    poin.value = "";
    rupiah.value = "";
  }
}
</script>

<template>
  <div class="space-y-4">
    <div class="bg-white rounded-2xl shadow p-4">
      <h2 class="font-semibold text-gray-800 mb-1">Penukaran Poin</h2>
      <p class="text-xs text-gray-400 mb-3">
        Warga harus hadir dan scan QR pakai HP + akunnya sendiri.
      </p>

      <CariWarga v-if="!warga" @select="warga = $event" />
      <template v-else>
        <div class="flex items-center justify-between bg-emerald-50 rounded-lg p-3 mb-3">
          <div>
            <p class="font-medium text-gray-800">{{ warga.nama }}</p>
            <p class="text-xs text-gray-500">{{ warga.no_hp }} · saldo {{ warga.saldo_poin }} poin</p>
          </div>
          <button @click="warga = null" class="text-sm text-red-600">Ganti</button>
        </div>

        <form @submit.prevent="buatPenukaran" class="space-y-3">
          <input v-model="poin" type="number" min="1" :max="warga.saldo_poin" required
            placeholder="Jumlah poin yang ditukar"
            class="w-full rounded-lg border border-gray-300 px-3 py-2.5" />
          <input v-model="rupiah" type="number" min="0" placeholder="Nominal rupiah (opsional)"
            class="w-full rounded-lg border border-gray-300 px-3 py-2.5" />
          <p v-if="error" class="text-sm text-red-600">{{ error }}</p>
          <button :disabled="loading"
            class="w-full bg-emerald-600 text-white font-semibold rounded-lg py-2.5 disabled:opacity-50">
            {{ loading ? "Membuat..." : "Buat Permintaan Penukaran" }}
          </button>
        </form>
      </template>
    </div>

    <!-- Modal QR full-screen -->
    <div v-if="aktif" class="fixed inset-0 bg-white z-40 flex flex-col items-center justify-center p-6">
      <template v-if="status === 'pending'">
        <h2 class="text-xl font-bold text-gray-800 mb-1">Scan QR Ini</h2>
        <p class="text-sm text-gray-500 mb-4 text-center">
          Minta <b>{{ aktif.warga_nama }}</b> scan pakai menu "Scan QR Penukaran" di HP-nya
        </p>
        <canvas ref="qrCanvas" class="rounded-xl border border-gray-200"></canvas>
        <p class="mt-4 text-2xl font-mono font-bold" :class="sisaDetik <= 30 ? 'text-red-600' : 'text-gray-700'">
          {{ Math.floor(sisaDetik / 60) }}:{{ String(sisaDetik % 60).padStart(2, "0") }}
        </p>
        <p class="text-sm text-gray-400">{{ aktif.poin_ditukar }} poin
          <template v-if="aktif.jumlah_rupiah != null"> · {{ formatRupiah(aktif.jumlah_rupiah) }}</template>
        </p>
        <p class="text-sm text-gray-400 mt-2 animate-pulse">Menunggu warga scan…</p>
        <button v-if="sisaDetik === 0" @click="buatUlangQr" :disabled="loading"
          class="mt-4 bg-emerald-600 text-white font-semibold rounded-lg px-6 py-2.5">
          QR kadaluarsa — Buat QR Baru
        </button>
      </template>

      <template v-else-if="status === 'confirmed'">
        <div class="text-6xl mb-3">✅</div>
        <h2 class="text-xl font-bold text-emerald-700 mb-1">Penukaran Dikonfirmasi</h2>
        <p class="text-gray-600 text-center">
          {{ aktif.warga_nama }} menukar <b>{{ aktif.poin_ditukar }} poin</b>.
          <template v-if="aktif.jumlah_rupiah != null">
            <br />Serahkan uang <b>{{ formatRupiah(aktif.jumlah_rupiah) }}</b> ke warga.
          </template>
          <template v-else><br />Serahkan uang tunai ke warga.</template>
        </p>
      </template>

      <template v-else>
        <div class="text-6xl mb-3">⌛</div>
        <h2 class="text-xl font-bold text-gray-700 mb-1">QR Kadaluarsa</h2>
        <p class="text-gray-500 mb-4">Belum discan dalam batas waktu.</p>
        <button @click="buatUlangQr" :disabled="loading"
          class="bg-emerald-600 text-white font-semibold rounded-lg px-6 py-2.5">
          Buat QR Baru
        </button>
      </template>

      <button @click="tutup" class="mt-8 text-gray-400 underline text-sm">Tutup</button>
    </div>
  </div>
</template>
