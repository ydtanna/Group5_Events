<script setup>
import { computed, onMounted } from 'vue'
import { useFetch } from '../composables/useFetch'
import { getEvents, getMembers, getRegistrations } from '../api'
import SummaryCard from '../components/SummaryCard.vue'
import StatusBadge from '../components/StatusBadge.vue'

const { data: events, loading: eventsLoading, error: eventsError, execute: fetchEvents } = useFetch()
const { data: members, loading: membersLoading, error: membersError, execute: fetchMembers } = useFetch()
const { data: registrations, loading: regsLoading, error: regsError, execute: fetchRegs } = useFetch()

onMounted(() => {
  fetchEvents(() => getEvents())
  fetchMembers(() => getMembers())
  fetchRegs(() => getRegistrations())
})

const isLoading = computed(() => eventsLoading.value || membersLoading.value || regsLoading.value)
const errorMsg = computed(() => eventsError.value || membersError.value || regsError.value)

// Summary counts
const totalEvents = computed(() => events.value?.length || 0)
const totalMembers = computed(() => members.value?.length || 0)
const totalRegistrations = computed(() => registrations.value?.length || 0)
const upcomingCount = computed(() =>
  events.value?.filter((e) => e.status === 'Upcoming').length || 0
)

// Recent events (last 5, newest first)
const recentEvents = computed(() => {
  if (!events.value) return []
  return [...events.value].slice(-5).reverse()
})

// Events by category
const eventsByCategory = computed(() => {
  if (!events.value) return []
  const counts = {}
  events.value.forEach((e) => {
    const cat = e.category || 'Other'
    counts[cat] = (counts[cat] || 0) + 1
  })
  return Object.entries(counts)
    .map(([category, count]) => ({ category, count }))
    .sort((a, b) => b.count - a.count)
})

const maxCategoryCount = computed(() => {
  if (!eventsByCategory.value.length) return 1
  return Math.max(...eventsByCategory.value.map((c) => c.count))
})

// Top members by registration count
const topMembers = computed(() => {
  if (!members.value || !registrations.value) return []
  const counts = {}
  registrations.value.forEach((r) => {
    counts[r.memberId] = (counts[r.memberId] || 0) + 1
  })
  const memberMap = {}
  members.value.forEach((m) => {
    memberMap[m.id] = m
  })
  return Object.entries(counts)
    .map(([id, count]) => ({
      member: memberMap[Number(id)],
      count,
    }))
    .filter((item) => item.member)
    .sort((a, b) => b.count - a.count)
    .slice(0, 5)
})
</script>

<template>
  <div>
    <div class="page-header">
      <h1>Dashboard</h1>
    </div>

    <div v-if="isLoading" class="loading">Loading dashboard data</div>
    <div v-else-if="errorMsg" class="error">{{ errorMsg }}</div>
    <template v-else>
      <!-- Summary Cards -->
      <div class="grid-4" style="margin-bottom: 1.5rem">
        <SummaryCard title="Total Events" :value="totalEvents" color="var(--color-primary)" />
        <SummaryCard title="Total Members" :value="totalMembers" color="var(--color-success)" />
        <SummaryCard title="Registrations" :value="totalRegistrations" color="var(--color-info)" />
        <SummaryCard title="Upcoming" :value="upcomingCount" color="var(--color-warning)" />
      </div>

      <!-- Recent Events -->
      <div class="card" style="margin-bottom: 1.5rem">
        <p class="card__title">Recent Events</p>
        <table v-if="recentEvents.length" class="data-table">
          <thead>
            <tr>
              <th>Title</th>
              <th>Date</th>
              <th>Location</th>
              <th>Status</th>
              <th>Category</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="event in recentEvents" :key="event.id">
              <td>{{ event.title }}</td>
              <td>{{ event.date }}</td>
              <td>{{ event.city }}<span v-if="event.city && event.country">, </span>{{ event.country }}</td>
              <td><StatusBadge :status="event.status" /></td>
              <td>{{ event.category }}</td>
            </tr>
          </tbody>
        </table>
        <p v-else class="empty">No events yet</p>
      </div>

      <!-- Two custom components -->
      <div class="grid-2">
        <!-- Events by Category -->
        <div class="card">
          <p class="card__title">Events by Category</p>
          <div v-if="eventsByCategory.length">
            <div v-for="item in eventsByCategory" :key="item.category" class="category-bar">
              <span class="category-bar__label">{{ item.category }}</span>
              <div class="category-bar__track">
                <div
                  class="category-bar__fill"
                  :style="{ width: (item.count / maxCategoryCount) * 100 + '%' }"
                >
                  {{ item.count }}
                </div>
              </div>
            </div>
          </div>
          <p v-else class="empty">No events yet</p>
        </div>

        <!-- Top Members -->
        <div class="card">
          <p class="card__title">Top Members</p>
          <div v-if="topMembers.length">
            <div v-for="(item, idx) in topMembers" :key="item.member.id" class="top-member-row">
              <span class="top-member-rank">{{ idx + 1 }}</span>
              <div class="top-member-info">
                <div class="top-member-name">{{ item.member.name }}</div>
                <div class="top-member-org">{{ item.member.organisation }}</div>
              </div>
              <span class="top-member-count">{{ item.count }}</span>
            </div>
          </div>
          <p v-else class="empty">No registrations yet</p>
        </div>
      </div>
    </template>
  </div>
</template>
