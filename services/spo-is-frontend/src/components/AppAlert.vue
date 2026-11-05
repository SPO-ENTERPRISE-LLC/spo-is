<script setup lang="ts">
import { AlertCircle, WifiOff, ShieldAlert, SearchX, CheckCircle2 } from 'lucide-vue-next'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'

const props = withDefaults(defineProps<{
  title?: string
  message: string
  kind?: 'offline' | 'server' | 'auth' | 'not_found' | 'warning'
  retryable?: boolean
}>(), {
  kind: 'server',
})

const emit = defineEmits<{ retry: [] }>()

const icons = {
  offline: WifiOff,
  server: AlertCircle,
  auth: ShieldAlert,
  not_found: SearchX,
  warning: AlertCircle,
}

const variants = {
  offline: 'default',
  server: 'destructive',
  auth: 'default',
  not_found: 'default',
  warning: 'default',
} as const
</script>

<template>
  <Alert :variant="variants[kind]" class="items-start">
    <component :is="icons[kind]" class="h-4 w-4" />
    <AlertTitle v-if="title">{{ title }}</AlertTitle>
    <AlertDescription class="space-y-2">
      <p>{{ message }}</p>
      <Button
        v-if="retryable"
        variant="outline"
        size="sm"
        class="mt-1"
        @click="emit('retry')"
      >
        <CheckCircle2 class="mr-1.5 h-3.5 w-3.5" />
        Попробовать снова
      </Button>
    </AlertDescription>
  </Alert>
</template>