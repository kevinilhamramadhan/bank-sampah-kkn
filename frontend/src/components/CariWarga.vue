<script setup>
import { ref, watch } from "vue";
import api from "../api";

const emit = defineEmits(["select"]);
const query = ref("");
const hasil = ref([]);
const loading = ref(false);
let debounce = null;

watch(query, (q) => {
  clearTimeout(debounce);
  if (!q) {
    hasil.value = [];
    return;
  }
  debounce = setTimeout(async () => {
    loading.value = true;
    try {
      const { data } = await api.get("/ops/warga", { params: { search: q } });
      hasil.value = data;
    } finally {
      loading.value = false;
    }
  }, 300);
});

function pilih(w) {
  emit("select", w);
  query.value = "";
  hasil.value = [];
}
</script>

<template>
  <div class="relative">
    <input v-model="query" placeholder="Cari warga (nama / no. HP)…"
      class="w-full rounded-lg border border-gray-300 px-3 py-2.5 focus:outline-none focus:ring-2 focus:ring-emerald-500" />
    <div v-if="query"
      class="absolute z-20 mt-1 w-full bg-white border border-gray-200 rounded-lg shadow max-h-64 overflow-y-auto">
      <p v-if="loading" class="p-3 text-sm text-gray-400">Mencari…</p>
      <p v-else-if="hasil.length === 0" class="p-3 text-sm text-gray-400">
        Tidak ada warga yang cocok.
      </p>
      <button v-for="w in hasil" :key="w.id" @click="pilih(w)"
        class="w-full text-left p-3 hover:bg-emerald-50 border-b border-gray-100 last:border-0">
        <p class="font-medium text-gray-800">{{ w.nama }}</p>
        <p class="text-xs text-gray-400">{{ w.no_hp }} · saldo {{ w.saldo_poin }} poin</p>
      </button>
    </div>
  </div>
</template>
