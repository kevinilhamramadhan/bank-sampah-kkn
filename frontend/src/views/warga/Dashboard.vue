<script setup>
import { onMounted, ref } from "vue";
import api, { formatRupiah, formatTanggal } from "../../api";
import { auth, logout } from "../../auth";

const me = ref(null);
const setoran = ref([]);
const penukaran = ref([]);
const tarif = ref([]);
const tab = ref("setoran");

const statusLabel = {
  pending: ["Menunggu", "bg-yellow-100 text-yellow-800"],
  confirmed: ["Berhasil", "bg-emerald-100 text-emerald-800"],
  expired: ["Kadaluarsa", "bg-gray-100 text-gray-600"],
  cancelled: ["Dibatalkan", "bg-red-100 text-red-700"],
};

const kategoriLabel = { organik: "Organik", anorganik: "Anorganik", b3: "B3" };

onMounted(async () => {
  const [a, b, c, d] = await Promise.all([
    api.get("/warga/me"),
    api.get("/warga/me/setoran"),
    api.get("/warga/me/penukaran"),
    api.get("/jenis-sampah"),
  ]);
  me.value = a.data;
  setoran.value = b.data;
  penukaran.value = c.data;
  tarif.value = d.data;
});
</script>

<template>
  <div class="min-h-dvh bg-gray-100 pb-8">
    <!-- Header + saldo -->
    <div class="bg-emerald-600 text-white px-4 pt-6 pb-16 rounded-b-3xl">
      <div class="max-w-md mx-auto">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-emerald-100 text-sm">Halo,</p>
            <p class="font-semibold text-lg">{{ auth.nama }}</p>
          </div>
          <button @click="logout" class="text-sm bg-emerald-700/60 px-3 py-1.5 rounded-lg">
            Keluar
          </button>
        </div>
      </div>
    </div>

    <div class="max-w-md mx-auto px-4 -mt-12 space-y-4">
      <div class="bg-white rounded-2xl shadow p-5 text-center">
        <p class="text-sm text-gray-500">Saldo Poin</p>
        <p class="text-4xl font-bold text-emerald-700 my-1">
          {{ me ? me.saldo_poin.toLocaleString("id-ID") : "…" }}
        </p>
        <p class="text-xs text-gray-400 mb-3">Tukar poin jadi uang di lokasi bank sampah</p>
        <router-link to="/scan"
          class="block w-full bg-emerald-600 text-white font-semibold rounded-lg py-2.5 active:bg-emerald-700">
          📷 Scan QR Penukaran
        </router-link>
      </div>

      <!-- Tabs -->
      <div class="bg-white rounded-2xl shadow overflow-hidden">
        <div class="grid grid-cols-3 text-sm font-semibold text-center border-b border-gray-100">
          <button v-for="t in [['setoran', 'Setoran'], ['penukaran', 'Penukaran'], ['tarif', 'Tarif Poin']]"
            :key="t[0]" @click="tab = t[0]"
            class="py-3"
            :class="tab === t[0] ? 'text-emerald-700 border-b-2 border-emerald-600' : 'text-gray-400'">
            {{ t[1] }}
          </button>
        </div>

        <!-- Riwayat setoran -->
        <div v-if="tab === 'setoran'" class="divide-y divide-gray-100">
          <p v-if="setoran.length === 0" class="p-5 text-center text-sm text-gray-400">
            Belum ada setoran. Ayo setor sampah pertamamu!
          </p>
          <div v-for="s in setoran" :key="s.id" class="p-4">
            <div class="flex justify-between items-center">
              <p class="text-xs text-gray-400">{{ formatTanggal(s.tanggal) }}</p>
              <p class="font-bold text-emerald-700">+{{ s.total_poin }} poin</p>
            </div>
            <ul class="mt-1 text-sm text-gray-600">
              <li v-for="(d, i) in s.details" :key="i" class="flex justify-between">
                <span>{{ d.jenis_sampah }} · {{ Number(d.berat_kg) }} kg</span>
                <span>{{ d.poin }} poin</span>
              </li>
            </ul>
          </div>
        </div>

        <!-- Riwayat penukaran -->
        <div v-else-if="tab === 'penukaran'" class="divide-y divide-gray-100">
          <p v-if="penukaran.length === 0" class="p-5 text-center text-sm text-gray-400">
            Belum ada penukaran poin.
          </p>
          <div v-for="p in penukaran" :key="p.id" class="p-4 flex justify-between items-center">
            <div>
              <p class="font-semibold text-gray-800">-{{ p.poin_ditukar }} poin</p>
              <p class="text-xs text-gray-400">{{ formatTanggal(p.created_at) }}</p>
              <p v-if="p.jumlah_rupiah != null" class="text-sm text-gray-600">
                {{ formatRupiah(p.jumlah_rupiah) }}
              </p>
            </div>
            <span class="text-xs font-semibold px-2.5 py-1 rounded-full"
              :class="statusLabel[p.status][1]">
              {{ statusLabel[p.status][0] }}
            </span>
          </div>
        </div>

        <!-- Tarif poin -->
        <div v-else class="divide-y divide-gray-100">
          <div v-for="j in tarif" :key="j.id" class="p-4 flex justify-between items-center">
            <div>
              <p class="font-medium text-gray-800">{{ j.nama }}</p>
              <p class="text-xs text-gray-400">{{ kategoriLabel[j.kategori] }}</p>
            </div>
            <p class="text-emerald-700 font-semibold">{{ j.poin_per_kg }} poin/kg</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
