<template>
  <div class="flex min-h-screen items-center justify-center px-4 py-10">
    <div v-show="!showSplash" class="glass-panel w-full max-w-md p-7 sm:p-9">
      <div class="mb-8 flex flex-col items-center text-center">
        <div
          class="mb-4 flex h-20 w-20 items-center justify-center rounded-3xl border border-white/80 bg-white/75 shadow-glass-sm dark:border-purple-300/20 dark:bg-purple-900/50"
        >
          <img src="@/assets/logo.svg" alt="Mini Mercado Ideal" class="h-12 w-12 dark:invert" />
        </div>
        <h1 class="text-2xl font-bold tracking-tight text-purple-950 dark:text-purple-50">
          Mini Mercado Ideal
        </h1>
        <p class="mt-1 text-sm text-slate-600 dark:text-purple-200/80">
          Acesse sua conta para gerenciar o estoque
        </p>
      </div>

      <form class="space-y-4" @submit.prevent="handleLogin">
        <BaseInput
          v-model="email"
          type="email"
          placeholder="Email corporativo"
          autocomplete="email"
          :icon="EnvelopeIcon"
          required
        />

        <BaseInput
          v-model="password"
          type="password"
          placeholder="Senha"
          autocomplete="current-password"
          :icon="LockClosedIcon"
          :show-password-toggle="true"
          required
        />

        <div
          v-if="errorMessage"
          class="rounded-xl border border-rose-300/70 bg-rose-100/70 p-3 text-xs font-medium text-rose-700 backdrop-blur-md dark:border-rose-400/30 dark:bg-rose-950/50 dark:text-rose-200"
        >
          {{ errorMessage }}
        </div>

        <BaseButton type="submit" :loading="authStore.isLoading">
          {{ authStore.isLoading ? 'Entrando...' : 'Entrar' }}
        </BaseButton>

        <div class="pt-2 text-center">
          <router-link
            to="/cadastro"
            class="text-sm font-medium text-purple-700 hover:text-purple-900 dark:text-purple-300 dark:hover:text-purple-100"
          >
            Ainda não tem conta? Cadastrar usuário
          </router-link>
        </div>
      </form>
    </div>

    <SplashScreen v-if="showSplash" @transition-complete="goToDashboard" />
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { EnvelopeIcon, LockClosedIcon } from '@heroicons/vue/24/outline'

import BaseButton from '@/components/ui/Login/BaseButton.vue'
import BaseInput from '@/components/ui/Login/BaseInput.vue'
import SplashScreen from '@/components/ui/Login/SplashScreen.vue'
import { useAuthStore } from '@/stores/useAuthStore'

const router = useRouter()
const authStore = useAuthStore()

const email = ref('')
const password = ref('')
const errorMessage = ref('')
const showSplash = ref(false)

const handleLogin = async (): Promise<void> => {
  if (!email.value.trim() || !password.value) {
    errorMessage.value = 'Preencha email e senha.'
    return
  }

  try {
    errorMessage.value = ''
    await authStore.login({ email: email.value.trim(), senha: password.value })
    showSplash.value = true
  } catch (err) {
    errorMessage.value = err instanceof Error ? err.message : 'Credenciais inválidas.'
  }
}

const goToDashboard = (): void => {
  showSplash.value = false
  void router.push({ name: 'dashboard' })
}
</script>
