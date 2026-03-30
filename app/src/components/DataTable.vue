<script setup>
defineProps({
  columns: { type: Array, required: true },
  rows: { type: Array, required: true },
  emptyMessage: { type: String, default: 'No data found' },
  showActions: { type: Boolean, default: true },
  selectedId: { type: Number, default: null },
})

const emit = defineEmits(['edit', 'delete', 'select'])
</script>

<template>
  <div class="card">
    <table v-if="rows.length" class="data-table">
      <thead>
        <tr>
          <th v-for="col in columns" :key="col.key">{{ col.label }}</th>
          <th v-if="showActions">Actions</th>
        </tr>
      </thead>
      <tbody>
        <tr
          v-for="row in rows"
          :key="row.id"
          :class="{ selected: selectedId === row.id }"
          @click="emit('select', row)"
          style="cursor: pointer"
        >
          <td v-for="col in columns" :key="col.key">
            <slot :name="col.key" :row="row" :value="row[col.key]">
              {{ row[col.key] }}
            </slot>
          </td>
          <td v-if="showActions">
            <div class="table-actions">
              <button class="btn btn--secondary btn--small" @click.stop="emit('edit', row)">Edit</button>
              <button class="btn btn--danger btn--small" @click.stop="emit('delete', row)">Delete</button>
            </div>
          </td>
        </tr>
      </tbody>
    </table>
    <p v-else class="empty">{{ emptyMessage }}</p>
  </div>
</template>
