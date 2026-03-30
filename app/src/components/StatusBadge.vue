<script setup>
import { computed } from 'vue'

const props = defineProps({
  status: { type: String, required: true },
})

const badgeClass = computed(() => `badge--${props.status.toLowerCase()}`)
</script>

<template>
  <span class="badge" :class="badgeClass">{{ status }}</span>
</template>
