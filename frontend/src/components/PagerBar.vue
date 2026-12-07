<template>
  <div
    v-if="total > pageSize"
    style="display: flex; align-items: center; justify-content: space-between; gap: 10px; padding: 8px 2px; flex-wrap: wrap"
  >
    <div style="font-size: 12px; color: var(--text-muted)">
      Showing {{ startItem }}–{{ endItem }} of {{ total }}
    </div>
    <div style="display: flex; align-items: center; gap: 6px">
      <button
        class="btn btn-secondary btn-sm"
        :disabled="modelValue <= 1"
        aria-label="Previous page"
        @click="$emit('update:modelValue', Math.max(1, modelValue - 1))"
      >
        <i class="ti ti-chevron-left"></i>
      </button>
      <span
        style="min-width: 44px; text-align: center; font-size: 12.5px; font-weight: 700; font-family: var(--font-mono); color: var(--text-primary)"
      >
        {{ modelValue }} / {{ totalPages }}
      </span>
      <button
        class="btn btn-secondary btn-sm"
        :disabled="modelValue >= totalPages"
        aria-label="Next page"
        @click="$emit('update:modelValue', Math.min(totalPages, modelValue + 1))"
      >
        <i class="ti ti-chevron-right"></i>
      </button>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  modelValue: { type: Number, required: true },
  total: { type: Number, required: true },
  pageSize: { type: Number, default: 12 },
})

defineEmits(['update:modelValue'])

const totalPages = computed(() => Math.max(1, Math.ceil(props.total / props.pageSize)))
const startItem = computed(() => (props.total ? (props.modelValue - 1) * props.pageSize + 1 : 0))
const endItem = computed(() => Math.min(props.total, props.modelValue * props.pageSize))
</script>
