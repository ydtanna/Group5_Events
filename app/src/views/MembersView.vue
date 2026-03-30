<script setup>
import { ref, computed, onMounted } from 'vue'
import { useFetch } from '../composables/useFetch'
import {
  getMembers,
  getEvents,
  getMemberRegistrations,
  createMember,
  updateMember,
  deleteMember,
  createRegistration,
  deleteRegistration,
} from '../api'
import DataTable from '../components/DataTable.vue'
import MemberForm from '../components/MemberForm.vue'
import RegistrationPanel from '../components/RegistrationPanel.vue'

const { data: members, loading: membersLoading, error: membersError, execute: fetchMembers } = useFetch()
const { data: events, loading: eventsLoading, error: eventsError, execute: fetchEvents } = useFetch()

const selectedMember = ref(null)
const memberRegistrations = ref([])
const regsLoading = ref(false)

const showForm = ref(false)
const editingMember = ref(null)
const formError = ref(null)

const columns = [
  { key: 'name', label: 'Name' },
  { key: 'email', label: 'Email' },
  { key: 'organisation', label: 'Organisation' },
  { key: 'memberSince', label: 'Member Since' },
]

// Events not already registered for the selected member
const availableEvents = computed(() => {
  if (!events.value) return []
  const registeredEventIds = new Set(memberRegistrations.value.map((r) => r.eventId))
  return events.value.filter((e) => !registeredEventIds.has(e.id))
})

onMounted(() => {
  fetchMembers(() => getMembers())
  fetchEvents(() => getEvents())
})

async function loadMemberRegistrations(memberId) {
  regsLoading.value = true
  try {
    memberRegistrations.value = await getMemberRegistrations(memberId)
  } catch (e) {
    memberRegistrations.value = []
  } finally {
    regsLoading.value = false
  }
}

function handleAdd() {
  editingMember.value = null
  showForm.value = true
  formError.value = null
}

function handleEdit(member) {
  editingMember.value = member
  showForm.value = true
  formError.value = null
}

async function handleSubmit(formData) {
  formError.value = null
  try {
    if (editingMember.value) {
      await updateMember(editingMember.value.id, formData)
    } else {
      await createMember(formData)
    }
    showForm.value = false
    editingMember.value = null
    await fetchMembers(() => getMembers())
  } catch (e) {
    formError.value = e.message
  }
}

async function handleDelete(member) {
  if (!confirm(`Delete "${member.name}"? This will also remove all their registrations.`)) return
  try {
    await deleteMember(member.id)
    if (selectedMember.value?.id === member.id) {
      selectedMember.value = null
      memberRegistrations.value = []
    }
    await fetchMembers(() => getMembers())
  } catch (e) {
    alert(e.message)
  }
}

function handleSelect(member) {
  if (selectedMember.value?.id === member.id) {
    selectedMember.value = null
    memberRegistrations.value = []
  } else {
    selectedMember.value = member
    loadMemberRegistrations(member.id)
  }
}

async function handleRegister(eventId) {
  try {
    await createRegistration({ eventId, memberId: selectedMember.value.id })
    await loadMemberRegistrations(selectedMember.value.id)
  } catch (e) {
    alert(e.message)
  }
}

async function handleUnregister(regId) {
  try {
    await deleteRegistration(regId)
    await loadMemberRegistrations(selectedMember.value.id)
  } catch (e) {
    alert(e.message)
  }
}
</script>

<template>
  <div>
    <div class="page-header">
      <h1>Members</h1>
      <button class="btn btn--primary" @click="handleAdd">+ Add Member</button>
    </div>

    <div v-if="formError" class="error">{{ formError }}</div>

    <MemberForm
      v-if="showForm"
      :member="editingMember"
      @submit="handleSubmit"
      @cancel="showForm = false"
    />

    <div v-if="membersLoading" class="loading">Loading members</div>
    <div v-else-if="membersError" class="error">{{ membersError }}</div>
    <template v-else>
      <DataTable
        :columns="columns"
        :rows="members || []"
        :selectedId="selectedMember?.id"
        @edit="handleEdit"
        @delete="handleDelete"
        @select="handleSelect"
      />
    </template>

    <RegistrationPanel
      v-if="selectedMember"
      :registrations="memberRegistrations"
      :availableItems="availableEvents"
      itemLabel="event"
      :loading="regsLoading"
      @register="handleRegister"
      @unregister="handleUnregister"
    />
  </div>
</template>
