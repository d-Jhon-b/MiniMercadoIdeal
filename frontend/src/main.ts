import { createPinia } from 'pinia'
import { createApp } from 'vue'

import App from '@/App.vue'
import '@/assets/main.css'
import router from '@/router'
import api from '@/services/api'
import { useAuthStore } from '@/stores/useAuthStore'
import { useThemeStore } from '@/stores/useThemeStore'

const app = createApp(App)
const pinia = createPinia()

app.use(pinia)
app.use(router)

const themeStore = useThemeStore(pinia)
themeStore.initTheme()

const authStore = useAuthStore(pinia)

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error?.response?.status === 401 && authStore.isAuthenticated) {
      authStore.logout()
      router.push({ name: 'login' })
    }
    return Promise.reject(error)
  },
)

app.mount('#app')
