import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'

import DefaultLayout from '@/components/layout/DefaultLayout.vue'
import { useAuthStore } from '@/stores/useAuthStore'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    redirect: '/login',
  },
  {
    path: '/login',
    name: 'login',
    component: () => import('@/pages/Login.vue'),
    meta: { requiresGuest: true, title: 'Entrar' },
  },
  {
    path: '/cadastro',
    name: 'cadastro',
    component: () => import('@/pages/Cadastro.vue'),
    meta: { requiresGuest: true, title: 'Criar Conta' },
  },
  {
    path: '/dashboard',
    component: DefaultLayout,
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'dashboard',
        component: () => import('@/pages/Dashboard.vue'),
        meta: { title: 'Dashboard' },
      },
      {
        path: '/produtos',
        name: 'produtos',
        component: () => import('@/pages/Produtos.vue'),
        meta: { title: 'Produtos' },
      },
      {
        path: '/estoque',
        name: 'estoque',
        component: () => import('@/pages/Estoque.vue'),
        meta: { title: 'Estoque' },
      },
      {
        path: '/checkout',
        name: 'checkout',
        component: () => import('@/pages/Checkout.vue'),
        meta: { title: 'Checkout' },
      },
      {
        path: '/notificacoes',
        name: 'notificacoes',
        component: () => import('@/pages/Notificacoes.vue'),
        meta: { title: 'Notificações' },
      },
    ],
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/dashboard',
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to) => {
  const authStore = useAuthStore()

  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    return { name: 'login' }
  }

  if (to.meta.requiresGuest && authStore.isAuthenticated) {
    return { name: 'dashboard' }
  }

  return true
})

export default router
