// frontend/src/router/index.js
import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    redirect: '/login'
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue')
  },
  {
    path: '/teachers',
    name: 'TeacherList',
    component: () => import('../views/TeacherList.vue')
  },
  {
    path: '/teachers/:id',
    name: 'TeacherDetail',
    component: () => import('../views/TeacherDetail.vue')
  },
  {
    path: '/contact/:teacherId',
    name: 'ContactTeacher',
    component: () => import('../views/ContactTeacher.vue')
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('../views/Register.vue')
  },
  // 家长端页面
  {
    path: '/parent/dashboard',
    name: 'ParentDashboard',
    component: () => import('../views/parent/ParentDashboard.vue')
  },
  {
    path: '/parent/orders',
    name: 'ParentOrders',
    component: () => import('../views/parent/ParentOrders.vue')
  },
  {
    path: '/parent/favorites',
    name: 'ParentFavorites',
    component: () => import('../views/parent/ParentFavorites.vue')
  },
 // 老师端页面
  {
    path: '/teacher/dashboard',
    name: 'TeacherDashboard',
    component: () => import('../views/teacher/TeacherDashboard.vue')
  },
  {
    path: '/teacher/profile',
    name: 'TeacherProfile',
    component: () => import('../views/teacher/TeacherProfile.vue')
  },
  {
    path: '/teacher/resume',
    name: 'TeacherResume',
    component: () => import('../views/teacher/TeacherResume.vue')
  },
  {
    path: '/teacher/contacts',
    name: 'TeacherContacts',
    component: () => import('../views/teacher/TeacherContacts.vue')
  },
  {
    path: '/teacher/reviews',
    name: 'TeacherReviews',
    component: () => import('../views/teacher/TeacherReviews.vue')
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router