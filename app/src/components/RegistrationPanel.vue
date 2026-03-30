<script setup>
import { ref } from 'vue'
import StatusBadge from './StatusBadge.vue'

defineProps({
  registrations: { type: Array, required: true },
  availableItems: { type: Array, required: true },
  itemLabel: { type: String, required: true },
  loading: { type: Boolean, default: false },
})

const emit = defineEmits(['register', 'unregister'])

const selectedId = ref('')

function handleRegister() {
  if (!selectedId.value) return
  emit('register', Number(selectedId.value))
  selectedId.value = ''
}
</script>

<template>
  <div class="registration-panel">
    <div class="registration-panel__header">
      <p class="card__title" style="margin-bottom: 0">Registrations</p>
    </div>

    <!-- Register form -->
    <div class="register-form">
      <select v-model="selectedId">
        <option value="">Select a {{ itemLabel }} to register</option>
        <option v-for="item in availableItems" :key="item.id" :value="item.id">
          {{ item.name || item.title }}
        </option>
      </select>
      <button class="btn btn--primary btn--small" @click="handleRegister" :disabled="!selectedId">
        Register
      </button>
    </div>

    <div v-if="loading" class="loading">Loading registrations</div>
    <template v-else>
      <table v-if="registrations.length" class="data-table">
        <thead>
          <tr v-if="itemLabel === 'member'">
            <th>Name</th>
            <th>Email</th>
            <th>Registered</th>
            <th>Status</th>
            <th>Actions</th>
          </tr>
          <tr v-else>
            <th>Event</th>
            <th>Date</th>
            <th>Event Status</th>
            <th>Reg. Status</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="reg in registrations" :key="reg.id">
            <template v-if="itemLabel === 'member'">
              <td>{{ reg.memberName }}</td>
              <td>{{ reg.memberEmail }}</td>
              <td>{{ reg.registeredAt }}</td>
              <td><StatusBadge :status="reg.status" /></td>
            </template>
            <template v-else>
              <td>{{ reg.eventTitle }}</td>
              <td>{{ reg.eventDate }}</td>
              <td><StatusBadge v-if="reg.eventStatus" :status="reg.eventStatus" /></td>
              <td><StatusBadge :status="reg.status" /></td>
            </template>
            <td>
              <button class="btn btn--danger btn--small" @click="emit('unregister', reg.id)">
                Unregister
              </button>
            </td>
          </tr>
        </tbody>
      </table>
      <p v-else class="empty">No registrations yet</p>
    </template>
  </div>
</template>
