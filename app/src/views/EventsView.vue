<script setup>
import { ref, computed, onMounted } from 'vue'
import { useFetch } from '../composables/useFetch'
import {
  getEvents,
  getMembers,
  getEventRegistrations,
  createEvent,
  updateEvent,
  deleteEvent,
  createRegistration,
  deleteRegistration,
} from '../api'
import DataTable from '../components/DataTable.vue'
import StatusBadge from '../components/StatusBadge.vue'
import EventForm from '../components/EventForm.vue'
import RegistrationPanel from '../components/RegistrationPanel.vue'

const { data: events, loading: eventsLoading, error: eventsError, execute: fetchEvents } = useFetch()
const { data: members, loading: membersLoading, error: membersError, execute: fetchMembers } = useFetch()

const selectedEvent = ref(null)
const eventRegistrations = ref([])
const regsLoading = ref(false)

const showForm = ref(false)
const editingEvent = ref(null)
const formError = ref(null)

const columns = [
  { key: 'title', label: 'Title' },
  { key: 'date', label: 'Date' },
  { key: 'location', label: 'Location' },
  { key: 'category', label: 'Category' },
  { key: 'status', label: 'Status' },
  { key: 'seats', label: 'Seats Left' },
]

// Add computed location and seats fields
const tableRows = computed(() => {
  if (!events.value) return []
  return events.value.map((e) => ({
    ...e,
    location: [e.city, e.country].filter(Boolean).join(', '),
    seats: e.capacity || 'N/A',
  }))
})

// Members not already registered for the selected event
const availableMembers = computed(() => {
  if (!members.value) return []
  const registeredIds = new Set(eventRegistrations.value.map((r) => r.memberId))
  return members.value.filter((m) => !registeredIds.has(m.id))
})

onMounted(() => {
  fetchEvents(() => getEvents())
  fetchMembers(() => getMembers())
})

async function loadEventRegistrations(eventId) {
  regsLoading.value = true
  try {
    eventRegistrations.value = await getEventRegistrations(eventId)
  } catch (e) {
    eventRegistrations.value = []
  } finally {
    regsLoading.value = false
  }
}

function handleAdd() {
  editingEvent.value = null
  showForm.value = true
  formError.value = null
}

function handleEdit(event) {
  editingEvent.value = event
  showForm.value = true
  formError.value = null
}

async function handleSubmit(formData) {
  formError.value = null
  try {
    if (editingEvent.value) {
      await updateEvent(editingEvent.value.id, formData)
    } else {
      await createEvent(formData)
    }
    showForm.value = false
    editingEvent.value = null
    await fetchEvents(() => getEvents())
  } catch (e) {
    formError.value = e.message
  }
}

async function handleDelete(event) {
  if (!confirm(`Delete "${event.title}"? This will also remove all its registrations.`)) return
  try {
    await deleteEvent(event.id)
    if (selectedEvent.value?.id === event.id) {
      selectedEvent.value = null
      eventRegistrations.value = []
    }
    await fetchEvents(() => getEvents())
  } catch (e) {
    alert(e.message)
  }
}

function handleSelect(event) {
  if (selectedEvent.value?.id === event.id) {
    selectedEvent.value = null
    eventRegistrations.value = []
  } else {
    selectedEvent.value = event
    loadEventRegistrations(event.id)
  }
}

async function handleRegister(memberId) {
  try {
    await createRegistration({ eventId: selectedEvent.value.id, memberId })
    await loadEventRegistrations(selectedEvent.value.id)
  } catch (e) {
    alert(e.message)
  }
}

async function handleUnregister(regId) {
  try {
    await deleteRegistration(regId)
    await loadEventRegistrations(selectedEvent.value.id)
  } catch (e) {
    alert(e.message)
  }
}
</script>

<template>
  <div>
    <div class="page-header">
      <h1>Events</h1>
      <button class="btn btn--primary" @click="handleAdd">+ Add Event</button>
    </div>

    <div v-if="formError" class="error">{{ formError }}</div>

    <EventForm
      v-if="showForm"
      :event="editingEvent"
      @submit="handleSubmit"
      @cancel="showForm = false"
    />

    <div v-if="eventsLoading" class="loading">Loading events</div>
    <div v-else-if="eventsError" class="error">{{ eventsError }}</div>
    <template v-else>
      <DataTable
        :columns="columns"
        :rows="tableRows"
        :selectedId="selectedEvent?.id"
        @edit="handleEdit"
        @delete="handleDelete"
        @select="handleSelect"
      >
        <template #status="{ value }">
          <StatusBadge :status="value" />
        </template>
      </DataTable>
    </template>

    <RegistrationPanel
      v-if="selectedEvent"
      :registrations="eventRegistrations"
      :availableItems="availableMembers"
      itemLabel="member"
      :loading="regsLoading"
      @register="handleRegister"
      @unregister="handleUnregister"
    />
  </div>
</template>
