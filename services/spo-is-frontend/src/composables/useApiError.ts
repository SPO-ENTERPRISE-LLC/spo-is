import { ref } from 'vue'
import { ApiError } from '@/api/client'

export function useApiError() {
  const error = ref<{ message: string; kind: ApiError['kind']; retryable: boolean } | null>(null)

  function set(e: unknown) {
    if (e instanceof ApiError) {
      error.value = { message: e.message, kind: e.kind, retryable: e.retryable }
    } else {
      error.value = {
        message: 'Что-то пошло не так. Попробуйте обновить страницу.',
        kind: 'unknown',
        retryable: true,
      }
      console.error('[UI] unexpected error', e)
    }
  }

  function clear() {
    error.value = null
  }

  return { error, set, clear }
}