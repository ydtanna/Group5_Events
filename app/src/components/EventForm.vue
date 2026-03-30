<script setup>
import { reactive, ref, onMounted, watch } from 'vue'
import { getCountries, getCities } from '../api'

const props = defineProps({
  event: { type: Object, default: null },
})

const emit = defineEmits(['submit', 'cancel'])

const form = reactive({
  title: '',
  description: '',
  date: '',
  time: '',
  country: '',
  city: '',
  venue: '',
  capacity: 0,
  price: 0,
  status: 'Upcoming',
  category: '',
})

const countries = ref([])
const cities = ref([])
const countriesLoading = ref(false)
const citiesLoading = ref(false)
const countriesError = ref(null)
const citiesError = ref(null)

// Track if we're in edit pre-fill mode (to avoid resetting city)
let isPreFilling = false

onMounted(async () => {
  // Load countries
  countriesLoading.value = true
  try {
    countries.value = await getCountries()
  } catch (e) {
    countriesError.value = e.message
  } finally {
    countriesLoading.value = false
  }

  // Pre-fill form if editing
  if (props.event) {
    isPreFilling = true
    Object.keys(form).forEach((key) => {
      if (props.event[key] !== undefined) {
        form[key] = props.event[key]
      }
    })
    // Load cities for existing country
    if (props.event.country) {
      await loadCities(props.event.country)
    }
    isPreFilling = false
  }
})

watch(
  () => form.country,
  async (newCountry) => {
    if (isPreFilling) return
    form.city = ''
    cities.value = []
    if (newCountry) {
      await loadCities(newCountry)
    }
  }
)

async function loadCities(country) {
  citiesLoading.value = true
  citiesError.value = null
  try {
    cities.value = await getCities(country)
  } catch (e) {
    citiesError.value = e.message
  } finally {
    citiesLoading.value = false
  }
}

function handleSubmit() {
  if (!form.title.trim()) return
  emit('submit', { ...form })
}
</script>

<template>
  <div class="form-container">
    <h3 style="margin-bottom: 1rem">{{ event ? 'Edit Event' : 'Add Event' }}</h3>
    <form @submit.prevent="handleSubmit">
      <div class="form-grid">
        <div class="form-group">
          <label>Title *</label>
          <input v-model="form.title" type="text" required placeholder="Event title" />
        </div>
        <div class="form-group">
          <label>Category</label>
          <select v-model="form.category">
            <option value="">Select category</option>
            <option value="Conference">Conference</option>
            <option value="Workshop">Workshop</option>
            <option value="Social">Social</option>
            <option value="Seminar">Seminar</option>
            <option value="Webinar">Webinar</option>
            <option value="Meetup">Meetup</option>
            <option value="Other">Other</option>
          </select>
        </div>
        <div class="form-group full-width">
          <label>Description</label>
          <textarea v-model="form.description" placeholder="Brief description"></textarea>
        </div>
        <div class="form-group">
          <label>Date</label>
          <input v-model="form.date" type="date" />
        </div>
        <div class="form-group">
          <label>Time</label>
          <input v-model="form.time" type="time" />
        </div>
        <div class="form-group">
          <label>Country</label>
          <select v-model="form.country" :disabled="countriesLoading">
            <option v-if="countriesLoading" value="">Loading countries...</option>
            <option v-else-if="countriesError" value="">Failed to load countries</option>
            <option v-else value="">Select a country</option>
            <option v-for="c in countries" :key="c.code" :value="c.name">{{ c.name }}</option>
          </select>
        </div>
        <div class="form-group">
          <label>City</label>
          <select v-model="form.city" :disabled="!form.country || citiesLoading">
            <option v-if="!form.country" value="">Select a country first</option>
            <option v-else-if="citiesLoading" value="">Loading cities...</option>
            <option v-else-if="citiesError" value="">Failed to load cities</option>
            <option v-else value="">Select a city</option>
            <option v-for="city in cities" :key="city" :value="city">{{ city }}</option>
          </select>
        </div>
        <div class="form-group">
          <label>Venue</label>
          <input v-model="form.venue" type="text" placeholder="Venue name or address" />
        </div>
        <div class="form-group">
          <label>Status</label>
          <select v-model="form.status">
            <option value="Upcoming">Upcoming</option>
            <option value="Ongoing">Ongoing</option>
            <option value="Completed">Completed</option>
          </select>
        </div>
        <div class="form-group">
          <label>Capacity</label>
          <input v-model.number="form.capacity" type="number" min="0" />
        </div>
        <div class="form-group">
          <label>Price</label>
          <input v-model.number="form.price" type="number" min="0" step="0.01" />
        </div>
      </div>
      <div class="form-actions">
        <button type="submit" class="btn btn--primary">{{ event ? 'Update' : 'Create' }} Event</button>
        <button type="button" class="btn btn--secondary" @click="emit('cancel')">Cancel</button>
      </div>
    </form>
  </div>
</template>
