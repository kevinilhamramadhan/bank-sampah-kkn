<script setup>
import { computed, onMounted, ref } from "vue";
import api, { errMsg, formatTanggal } from "../../api";
import CariWarga from "../../components/CariWarga.vue";

const warga = ref(null);
const jenisList = ref([]);
const items = ref([{ jenis_sampah_id: "", berat_kg: "" }]);
const error = ref("");
const sukses = ref("");
const loading = ref(false);
const riwayat = ref([]);

const totalPoin = computed(() =>
  items.value.reduce((sum, it) => {
    const jenis = jenisList.value.find((j) => j.id === it.jenis_sampah_id);
    if (!jenis || !it.berat_kg) return sum;
    return sum + Math.round(Number(it.berat_kg) * jenis.poin_per_kg);
  }, 0)
);

async function muatRiwayat() {
  const { data } = await api.get("/ops/setoran");
  riwayat.value = data;
}

onMounted(async () => {
  const { data } = await api.get("/ops/jenis-sampah");
  jenisList.value = data;
  await muatRiwayat();
});

function tambahBaris() {
  items.value.push({ jenis_sampah_id: "", berat_kg: "" });
}

function hapusBaris(i) {
  items.value.splice(i, 1);
}

async function submit() {
  error.value = "";
  sukses.value = "";
  loading.value = true;
  try {
    const { data } = await api.post("/ops/setoran", {
      warga_id: warga.value.id,
      items: items.value.map((it) => ({
        jenis_sampah_id: it.jenis_sampah_id,
        berat_kg: it.berat_kg,
      })),
    });
    sukses.value = `Setoran ${warga.value.nama} tersimpan: +${data.total_poin} poin`;
    warga.value = null;
    items.value = [{ jenis_sampah_id: "", berat_kg: "" }];
    await muatRiwayat();
  } catch (e) {
    error.value = errMsg(e);
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <div class="space-y-4">
    <div class="bg-white rounded-2xl shadow p-4">
      <h2 class="font-semibold text-gray-800 mb-3">Input Setoran Sampah</h2>

      <CariWarga v-if="!warga" @select="warga = $event" />
      <div v-else class="flex items-center justify-between bg-emerald-50 rounded-lg p-3 mb-3">
        <div>
          <p class="font-medium text-gray-800">{{ warga.nama }}</p>
          <p class="text-xs text-gray-500">{{ warga.no_hp }} · saldo {{ warga.saldo_poin }} poin</p>
        </div>
        <button @click="warga = null" class="text-sm text-red-600">Ganti</button>
      </div>

      <form v-if="warga" @submit.prevent="submit" class="space-y-3">
        <div v-for="(it, i) in items" :key="i" class="flex gap-2 items-center">
          <select v-model="it.jenis_sampah_id" required
            class="flex-1 rounded-lg border border-gray-300 px-2 py-2.5 bg-white">
            <option value="" disabled>Pilih jenis sampah</option>
            <option v-for="j in jenisList" :key="j.id" :value="j.id">
              {{ j.nama }} ({{ j.poin_per_kg }}/kg)
            </option>
          </select>
          <input v-model="it.berat_kg" type="number" step="0.01" min="0.01" required placeholder="kg"
            class="w-20 rounded-lg border border-gray-300 px-2 py-2.5" />
          <button v-if="items.length > 1" type="button" @click="hapusBaris(i)"
            class="text-red-500 text-xl px-1">✕</button>
        </div>

        <button type="button" @click="tambahBaris" class="text-sm text-emerald-700 font-semibold">
          + Tambah jenis sampah
        </button>

        <div class="flex justify-between items-center bg-gray-50 rounded-lg p-3">
          <span class="text-sm text-gray-600">Total poin</span>
          <span class="font-bold text-emerald-700 text-lg">{{ totalPoin }}</span>
        </div>

        <p v-if="error" class="text-sm text-red-600">{{ error }}</p>
        <button :disabled="loading"
          class="w-full bg-emerald-600 text-white font-semibold rounded-lg py-2.5 disabled:opacity-50">
          {{ loading ? "Menyimpan..." : "Simpan Setoran" }}
        </button>
      </form>

      <p v-if="sukses" class="text-sm text-emerald-700 mt-3">✅ {{ sukses }}</p>
    </div>

    <div class="bg-white rounded-2xl shadow overflow-hidden">
      <h2 class="font-semibold text-gray-800 p-4 pb-2">Riwayat Setoran</h2>
      <p v-if="riwayat.length === 0" class="p-4 pt-0 text-sm text-gray-400">Belum ada setoran.</p>
      <div v-for="s in riwayat" :key="s.id" class="p-4 border-t border-gray-100">
        <div class="flex justify-between items-center">
          <p class="font-medium text-gray-800">{{ s.warga_nama }}</p>
          <p class="font-bold text-emerald-700">+{{ s.total_poin }}</p>
        </div>
        <p class="text-xs text-gray-400">{{ formatTanggal(s.tanggal) }}</p>
        <ul class="mt-1 text-sm text-gray-600">
          <li v-for="(d, i) in s.details" :key="i">
            {{ d.jenis_sampah }} · {{ Number(d.berat_kg) }} kg · {{ d.poin }} poin
          </li>
        </ul>
      </div>
    </div>
  </div>
</template>
