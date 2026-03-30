<script setup>
import { reactive, onMounted } from 'vue'

const props = defineProps({
  member: { type: Object, default: null },
})

const emit = defineEmits(['submit', 'cancel'])

const form = reactive({
  name: '',
  email: '',
  phone: '',
  organisation: '',
  memberSince: '',
})

onMounted(() => {
  if (props.member) {
    Object.keys(form).forEach((key) => {
      if (props.member[key] !== undefined) {
        form[key] = props.member[key]
      }
    })
  }
})

function handleSubmit() {
  if (!form.name.trim() || !form.email.trim()) return
  emit('submit', { ...form })
}
</script>

<template>
  <div class="form-container">
    <h3 style="margin-bottom: 1rem">{{ member ? 'Edit Member' : 'Add Member' }}</h3>
    <form @submit.prevent="handleSubmit">
      <div class="form-grid">
        <div class="form-group">
          <label>Name *</label>
          <input v-model="form.name" type="text" required placeholder="Full name" />
        </div>
        <div class="form-group">
          <label>Email *</label>
          <input v-model="form.email" type="email" required placeholder="email@example.com" />
        </div>
        <div class="form-group">
          <label>Phone</label>
          <input v-model="form.phone" type="text" placeholder="Contact number" />
        </div>
        <div class="form-group">
          <label>Organisation</label>
          <input v-model="form.organisation" type="text" placeholder="Company or institution" />
        </div>
        <div class="form-group">
          <label>Member Since</label>
          <input v-model="form.memberSince" type="date" />
        </div>
      </div>
      <div class="form-actions">
        <button type="submit" class="btn btn--primary">{{ member ? 'Update' : 'Create' }} Member</button>
        <button type="button" class="btn btn--secondary" @click="emit('cancel')">Cancel</button>
      </div>
    </form>
  </div>
</template>
