<script setup>
import { onMounted, ref } from "vue";
import api, { errMsg } from "../../api";

const list = ref([]);
const form = ref(null); // null = tertutup, {id?, nama, kategori, poin_per_kg}
const error = ref("");
const loading = ref(false);

const kategoriLabel = { organik: "Organik", anorganik: "Anorganik", b3: "B3" };

async function muat() {
  const { data } = await api.get("/ops/jenis-sampah");
  list.value = data;
}
onMounted(muat);

function bukaTambah() {
  error.value = "";
  form.value = { nama: "", kategori: "anorganik", poin_per_kg: "" };
}

function bukaEdit(j) {
  error.value = "";
  form.value = { ...j };
}

async function simpan() {
  error.value = "";
  loading.value = true;
  try {
    const body = {
      nama: form.value.nama,
      kategori: form.value.kategori,
      poin_per_kg: Number(form.value.poin_per_kg),
    };
    if (form.value.id) await api.put(`/ops/jenis-sampah/${form.value.id}`, body);
    else await api.post("/ops/jenis-sampah", body);
    form.value = null;
    await muat();
  } catch (e) {
    error.value = errMsg(e);
  } finally {
    loading.value = false;
  }
}

async function hapus(j) {
  if (!confirm(`Hapus "${j.nama}"?`)) return;
  try {
    await api.delete(`/ops/jenis-sampah/${j.id}`);
    await muat();
  } catch (e) {
    alert(errMsg(e));
  }
}
</script>

<template>
  <div class="space-y-4">
    <div class="flex items-center justify-between">
      <h2 class="font-semibold text-gray-800">Jenis Sampah & Tarif</h2>
      <button @click="bukaTambah"
        class="bg-emerald-600 text-white text-sm font-semibold px-3 py-2 rounded-lg">
        + Tambah
      </button>
    </div>

    <div class="bg-white rounded-2xl shadow divide-y divide-gray-100">
      <p v-if="list.length === 0" class="p-4 text-sm text-gray-400">
        Belum ada jenis sampah. Tambahkan dulu.
      </p>
      <div v-for="j in list" :key="j.id" class="p-4 flex items-center justify-between">
        <div>
          <p class="font-medium text-gray-800">{{ j.nama }}</p>
          <p class="text-xs text-gray-400">
            {{ kategoriLabel[j.kategori] }} · {{ j.poin_per_kg }} poin/kg
          </p>
        </div>
        <div class="flex gap-3 text-sm">
          <button @click="bukaEdit(j)" class="text-emerald-700 font-semibold">Ubah</button>
          <button @click="hapus(j)" class="text-red-600">Hapus</button>
        </div>
      </div>
    </div>

    <!-- Modal form -->
    <div v-if="form" class="fixed inset-0 bg-black/50 z-30 flex items-end sm:items-center justify-center"
      @click.self="form = null">
      <div class="bg-white w-full max-w-md rounded-t-2xl sm:rounded-2xl p-5">
        <h3 class="font-semibold text-gray-800 mb-4">
          {{ form.id ? "Ubah Jenis Sampah" : "Tambah Jenis Sampah" }}
        </h3>
        <form @submit.prevent="simpan" class="space-y-3">
          <input v-model="form.nama" required minlength="2" placeholder="Nama (contoh: Botol Plastik)"
            class="w-full rounded-lg border border-gray-300 px-3 py-2.5" />
          <select v-model="form.kategori" class="w-full rounded-lg border border-gray-300 px-3 py-2.5 bg-white">
            <option value="organik">Organik</option>
            <option value="anorganik">Anorganik</option>
            <option value="b3">B3 (bahan berbahaya)</option>
          </select>
          <input v-model="form.poin_per_kg" type="number" min="1" required placeholder="Poin per kg"
            class="w-full rounded-lg border border-gray-300 px-3 py-2.5" />
          <p v-if="error" class="text-sm text-red-600">{{ error }}</p>
          <div class="flex gap-2">
            <button type="button" @click="form = null"
              class="flex-1 border border-gray-300 rounded-lg py-2.5 text-gray-600">Batal</button>
            <button :disabled="loading"
              class="flex-1 bg-emerald-600 text-white font-semibold rounded-lg py-2.5 disabled:opacity-50">
              Simpan
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>
