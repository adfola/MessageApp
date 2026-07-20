<template>
  <!-- @ts-nocheck -->
  <component
    :is="iconComponent"
    :size="Number(size)"
    :stroke-width="Number(strokeWidth)"
    :class="classes"
    v-bind="$attrs"
  />
</template>

<script setup lang="ts">
import { computed } from 'vue'
import * as LucideIcons from 'lucide-vue-next'

interface Props {
  name: string
  size?: number | string
  strokeWidth?: number | string
  class?: string
}

const props = withDefaults(defineProps<Props>(), {
  size: 24,
  strokeWidth: 2,
})

// eslint-disable-next-line @typescript-eslint/no-explicit-any
const iconComponent = computed((): any => {
  const icon = (LucideIcons as Record<string, unknown>)[props.name]
  if (!icon) {
    console.warn(`Icon "${props.name}" not found in lucide-vue-next`)
    return LucideIcons.AlertCircle
  }
  return icon
})

const classes = computed(() => {
  return props.class || ''
})
</script>
