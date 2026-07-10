<script setup>
import { Html5Qrcode } from "html5-qrcode";
import { onBeforeUnmount, onMounted, ref } from "vue";
import api, { errMsg, formatRupiah } from "../../api";

const state = ref("scanning"); // scanning | loading | success | error
const error = ref("");
const hasil = ref(null);
let scanner = null;
let busy = false;

async function stopScanner() {
  if (scanner?.isScanning) {
    try {
      await scanner.stop();
    } catch {}
  }
}

async function onScan(decodedText) {
  if (busy) return;
  busy = true;
  state.value = "loading";
  await stopScanner();
  try {
    const { data } = await api.post("/penukaran/scan", { token: decodedText });
    hasil.value = data;
    state.value = "success";
  } catch (e) {
    error.value = errMsg(e);
    state.value = "error";
  }
}

async function mulai() {
  busy = false;
  error.value = "";
  state.value = "scanning";
  try {
    scanner = scanner || new Html5Qrcode("qr-reader");
    await scanner.start(
      { facingMode: "environment" },
      { fps: 10, qrbox: { width: 250, height: 250 } },
      onScan
    );
  } catch (e) {
    error.value = "Kamera tidak bisa diakses. Izinkan akses kamera lalu coba lagi.";
    state.value = "error";
  }
}

onMounted(mulai);
onBeforeUnmount(stopScanner);
</script>

<template>
  <div class="min-h-dvh bg-gray-900 text-white flex flex-col">
    <div class="flex items-center justify-between p-4">
      <h1 class="font-semibold">Scan QR Penukaran</h1>
      <router-link to="/dashboard" class="text-sm bg-white/10 px-3 py-1.5 rounded-lg">
        Tutup
      </router-link>
    </div>

    <div class="flex-1 flex flex-col items-center justify-center px-4 pb-10">
      <div v-show="state === 'scanning'" class="w-full max-w-sm">
        <div id="qr-reader" class="rounded-2xl overflow-hidden"></div>
        <p class="text-center text-sm text-gray-300 mt-4">
          Arahkan kamera ke QR di layar petugas
        </p>
      </div>

      <p v-if="state === 'loading'" class="text-gray-300">Memproses penukaran…</p>

      <div v-if="state === 'success'" class="text-center max-w-sm w-full">
        <div class="text-6xl mb-3">✅</div>
        <h2 class="text-xl font-bold mb-1">Penukaran Berhasil!</h2>
        <div class="bg-white/10 rounded-2xl p-4 my-4 space-y-1 text-sm">
          <p>Poin ditukar: <b>{{ hasil.poin_ditukar }}</b></p>
          <p v-if="hasil.jumlah_rupiah != null">Nominal: <b>{{ formatRupiah(hasil.jumlah_rupiah) }}</b></p>
          <p>Sisa saldo: <b>{{ hasil.saldo_poin }} poin</b></p>
        </div>
        <p class="text-sm text-gray-300 mb-4">Silakan terima uang dari petugas.</p>
        <router-link to="/dashboard"
          class="block bg-emerald-600 font-semibold rounded-lg py-2.5">
          Kembali ke Dashboard
        </router-link>
      </div>

      <div v-if="state === 'error'" class="text-center max-w-sm w-full">
        <div class="text-6xl mb-3">⚠️</div>
        <p class="mb-4">{{ error }}</p>
        <button @click="mulai" class="w-full bg-emerald-600 font-semibold rounded-lg py-2.5 mb-2">
          Coba Scan Lagi
        </button>
        <router-link to="/dashboard" class="block text-sm text-gray-300 underline">
          Kembali ke Dashboard
        </router-link>
      </div>
    </div>
  </div>
</template>
