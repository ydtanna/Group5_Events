import { createRouter, createWebHistory } from 'vue-router'
import DashboardView from '../views/DashboardView.vue'
import EventsView from '../views/EventsView.vue'
import MembersView from '../views/MembersView.vue'

const routes = [
  { path: '/', name: 'Dashboard', component: DashboardView },
  { path: '/events', name: 'Events', component: EventsView },
  { path: '/members', name: 'Members', component: MembersView },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
