<script setup>
defineProps({
  title: { type: String, required: true },
  value: { type: [Number, String], required: true },
  subtitle: { type: String, default: '' },
  color: { type: String, default: 'var(--color-primary)' },
})
</script>

<template>
  <div class="summary-card" :style="{ borderLeftColor: color }">
    <p class="summary-card__title">{{ title }}</p>
    <p class="summary-card__value">{{ value }}</p>
    <p v-if="subtitle" class="summary-card__subtitle">{{ subtitle }}</p>
  </div>
</template>
