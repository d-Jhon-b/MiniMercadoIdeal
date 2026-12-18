<template>
  <div class="liquid-canvas min-h-screen text-slate-800 transition-colors duration-300 dark:text-purple-50">
    <router-view />
    <GlassToastContainer />
  </div>
</template>

<script setup lang="ts">
import GlassToastContainer from '@/components/ui/GlassToastContainer.vue'
</script>
