<script setup>
import { auth, logout } from "../../auth";

const menu = [
  { to: "/ops/setoran", label: "Setoran", icon: "🗑️" },
  { to: "/ops/penukaran", label: "Penukaran", icon: "💸" },
  { to: "/ops/jenis-sampah", label: "Jenis Sampah", icon: "📋" },
];
</script>

<template>
  <div class="min-h-dvh bg-gray-100 pb-20">
    <div class="bg-emerald-700 text-white px-4 py-4 sticky top-0 z-10">
      <div class="max-w-md mx-auto flex items-center justify-between">
        <div>
          <p class="font-bold">♻️ Bank Sampah — Petugas</p>
          <p class="text-xs text-emerald-200">{{ auth.nama }}</p>
        </div>
        <button @click="logout" class="text-sm bg-emerald-800/70 px-3 py-1.5 rounded-lg">
          Keluar
        </button>
      </div>
    </div>

    <div class="max-w-md mx-auto px-4 py-4">
      <router-view />
    </div>

    <!-- Bottom nav -->
    <nav class="fixed bottom-0 inset-x-0 bg-white border-t border-gray-200">
      <div class="max-w-md mx-auto grid grid-cols-3 text-center text-xs">
        <router-link v-for="m in menu" :key="m.to" :to="m.to" class="py-2.5"
          active-class="text-emerald-700 font-bold" exact-active-class="text-emerald-700 font-bold">
          <span class="block text-xl">{{ m.icon }}</span>
          {{ m.label }}
        </router-link>
      </div>
    </nav>
  </div>
</template>
