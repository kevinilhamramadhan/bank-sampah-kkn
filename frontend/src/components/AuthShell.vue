<script setup>
defineProps({ title: String, subtitle: String });
</script>

<template>
  <div class="min-h-dvh bg-emerald-50 flex flex-col justify-center px-4 py-8">
    <div class="w-full max-w-sm mx-auto">
      <div class="text-center mb-6">
        <div class="text-4xl mb-2">♻️</div>
        <h1 class="text-2xl font-bold text-emerald-800">Bank Sampah</h1>
        <p v-if="subtitle" class="text-sm text-emerald-700 mt-1">{{ subtitle }}</p>
      </div>
      <div class="bg-white rounded-2xl shadow p-5">
        <h2 v-if="title" class="text-lg font-semibold text-gray-800 mb-4">{{ title }}</h2>
        <slot />
      </div>
      <div class="text-center mt-4 text-sm text-gray-500">
        <slot name="footer" />
      </div>
    </div>
  </div>
</template>
