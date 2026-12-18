<template>
  <div class="flex min-h-screen items-center justify-center px-4 py-10">
    <div class="glass-panel w-full max-w-md p-7 sm:p-9">
      <div class="mb-8 flex flex-col items-center text-center">
        <div
          class="mb-4 flex h-20 w-20 items-center justify-center rounded-3xl border border-white/80 bg-white/75 shadow-glass-sm dark:border-purple-300/20 dark:bg-purple-900/50"
        >
          <img src="@/assets/logo.svg" alt="Mini Mercado Ideal" class="h-12 w-12 dark:invert" />
        </div>
        <h1 class="text-2xl font-bold tracking-tight text-purple-950 dark:text-purple-50">
          Criar Conta
        </h1>
        <p class="mt-1 text-sm text-slate-600 dark:text-purple-200/80">
          Cadastre-se no sistema Mini Mercado Ideal
        </p>
      </div>

      <form class="space-y-4" @submit.prevent="handleSubmit">
        <div>
          <BaseInput
            v-model="email"
            type="email"
            placeholder="Email"
            autocomplete="email"
            :icon="EnvelopeIcon"
            @blur="validateEmail"
          />
          <p v-if="emailError" class="mt-1 text-xs text-rose-600 dark:text-rose-300">
            {{ emailError }}
          </p>
        </div>

        <div>
          <BaseInput
            v-model="password"
            type="password"
            placeholder="Senha (mínimo 8 caracteres)"
            autocomplete="new-password"
            :icon="LockClosedIcon"
            :show-password-toggle="true"
            @blur="validatePassword"
          />
          <p v-if="passwordError" class="mt-1 text-xs text-rose-600 dark:text-rose-300">
            {{ passwordError }}
          </p>
        </div>

        <BaseButton type="submit" :loading="authStore.isLoading">
          {{ authStore.isLoading ? 'Cadastrando...' : 'Cadastrar' }}
        </BaseButton>

        <div class="pt-2 text-center">
          <router-link
            to="/login"
            class="text-sm font-medium text-purple-700 hover:text-purple-900 dark:text-purple-300 dark:hover:text-purple-100"
          >
            Já possui conta? Voltar para Login
          </router-link>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { EnvelopeIcon, LockClosedIcon } from '@heroicons/vue/24/outline'

import BaseButton from '@/components/ui/Login/BaseButton.vue'
import BaseInput from '@/components/ui/Login/BaseInput.vue'
import { useAuthStore } from '@/stores/useAuthStore'
import { useToastStore } from '@/stores/useToastStore'

const router = useRouter()
const authStore = useAuthStore()
const toastStore = useToastStore()

const email = ref('')
const password = ref('')
const emailError = ref('')
const passwordError = ref('')

const validateEmail = (): void => {
  const regex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  if (!email.value.trim()) {
    emailError.value = 'Email é obrigatório.'
  } else if (!regex.test(email.value.trim())) {
    emailError.value = 'Informe um email válido.'
  } else {
    emailError.value = ''
  }
}

const validatePassword = (): void => {
  if (!password.value) {
    passwordError.value = 'Senha é obrigatória.'
  } else if (password.value.length < 8) {
    passwordError.value = 'A senha deve conter no mínimo 8 caracteres.'
  } else {
    passwordError.value = ''
  }
}

const handleSubmit = async (): Promise<void> => {
  validateEmail()
  validatePassword()
  if (emailError.value || passwordError.value) return

  try {
    await authStore.register({ email: email.value.trim(), senha: password.value })
    toastStore.notify('Cadastro realizado com sucesso!', 'success', 'Faça login para acessar.')
    await router.push({ name: 'login' })
  } catch (err) {
    toastStore.notify(
      'Não foi possível cadastrar',
      'error',
      err instanceof Error ? err.message : undefined,
    )
  }
}
</script>
