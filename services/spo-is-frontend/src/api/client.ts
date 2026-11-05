import axios, { AxiosError } from 'axios'

export type ApiErrorKind =
  | 'offline'      // сервер недоступен / нет сети
  | 'timeout'      // не ответил вовремя
  | 'unauthorized' // 401
  | 'forbidden'    // 403
  | 'not_found'    // 404
  | 'conflict'     // 409
  | 'validation'   // 422
  | 'server'       // 500
  | 'unknown'

export class ApiError extends Error {
  kind: ApiErrorKind
  status: number | null
  retryable: boolean
  technical: string

  constructor(message: string, kind: ApiErrorKind, status: number | null, technical: string) {
    super(message)
    this.name = 'ApiError'
    this.kind = kind
    this.status = status
    this.retryable = ['offline', 'timeout', 'server'].includes(kind)
    this.technical = technical
  }
}

function humanMessage(kind: ApiErrorKind): string {
  switch (kind) {
    case 'offline':
      return 'Сейчас не получается связаться с сервером. Проверьте интернет и попробуйте ещё раз через минуту.'
    case 'timeout':
      return 'Сервер слишком долго не отвечает. Попробуйте позже или обновите страницу.'
    case 'unauthorized':
      return 'Срок действия вашего входа истёк. Войдите заново.'
    case 'forbidden':
      return 'У вас нет доступа к этому разделу.'
    case 'not_found':
      return 'Запись не найдена. Возможно, её удалили.'
    case 'conflict':
      return 'Такая запись уже существует. Проверьте введённые данные.'
    case 'validation':
      return 'Проверьте правильность заполнения полей.'
    case 'server':
      return 'На сервере произошла ошибка. Сервер недоступен — попробуйте позже.'
    default:
      return 'Что-то пошло не так. Попробуйте обновить страницу.'
  }
}

function kindForStatus(status: number): ApiErrorKind {
  if (status === 401) return 'unauthorized'
  if (status === 403) return 'forbidden'
  if (status === 404) return 'not_found'
  if (status === 409) return 'conflict'
  if (status === 422) return 'validation'
  if (status >= 500) return 'server'
  return 'unknown'
}

function extractDetail(data: unknown): string | null {
  if (!data || typeof data !== 'object') return null
  const detail = (data as { detail?: unknown }).detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    const parts = detail
      .map((d: { msg?: string; loc?: unknown[] }) => {
        const field = Array.isArray(d.loc) ? d.loc.slice(1).join('.') : ''
        return field ? `${field}: ${d.msg ?? ''}` : d.msg ?? ''
      })
      .filter(Boolean)
    return parts.length ? parts.join('; ') : null
  }
  return null
}

export const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? '/api/v1',
  timeout: 20000,
})

http.interceptors.response.use(
  (r) => r,
  (error: AxiosError) => {
    // ничего не пришло ну или нету сведений
    if (!error.response) {
      const isTimeout = error.code === 'ECONNABORTED'
      const kind: ApiErrorKind = isTimeout ? 'timeout' : 'offline'
      const technical = isTimeout
        ? `Timeout after 20s: ${error.config?.method?.toUpperCase()} ${error.config?.url}`
        : `Network error: ${error.message} (${error.config?.method?.toUpperCase()} ${error.config?.url})`

      console.error('[API]', technical)
      return Promise.reject(new ApiError(humanMessage(kind), kind, null, technical))
    }

    const status = error.response.status
    const kind = kindForStatus(status)
    const detail = extractDetail(error.response.data)
    const technical = `HTTP ${status} ${error.config?.method?.toUpperCase()} ${error.config?.url}${detail ? ` — ${detail}` : ''}`

    console.error('[API]', technical)

    // для 422 показываем конкретное поле если оно есть короч
    const message = kind === 'validation' && detail
      ? `Проверьте поле: ${detail}`
      : humanMessage(kind)

    return Promise.reject(new ApiError(message, kind, status, technical))
  },
)