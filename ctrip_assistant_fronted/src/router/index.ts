import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

function isDemoEntry(to: { query: Record<string, unknown> }) {
  return to.query.demo === '1'
}

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      redirect: '/assistant',
    },
    {
      path: '/login',
      component: () => import('../layouts/AuthLayout.vue'),
      children: [
        {
          path: '',
          name: 'login',
          component: () => import('../views/auth/LoginView.vue'),
          meta: { guestOnly: true },
        },
      ],
    },
    {
      path: '/register',
      component: () => import('../layouts/AuthLayout.vue'),
      children: [
        {
          path: '',
          name: 'register',
          component: () => import('../views/auth/RegisterView.vue'),
          meta: { guestOnly: true },
        },
      ],
    },
    {
      path: '/assistant',
      component: () => import('../layouts/AppLayout.vue'),
      children: [
        {
          path: '',
          name: 'assistant',
          component: () => import('../views/assistant/AssistantView.vue'),
          meta: { requiresAuth: true },
        },
      ],
    },
  ],
})

router.beforeEach((to) => {
  const authStore = useAuthStore()

  if (to.meta.requiresAuth && !authStore.isLoggedIn && !isDemoEntry(to)) {
    return { name: 'login' }
  }

  if (to.meta.guestOnly && authStore.isLoggedIn) {
    return { name: 'assistant' }
  }

  return true
})

export default router
