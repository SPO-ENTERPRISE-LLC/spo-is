<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { Download, File, FolderOpen, Search, Upload } from 'lucide-vue-next'
import { educationApi } from '@/api/education'
import { ApiError } from '@/api/client'
import type { FileMeta } from '@/api/types'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import AppAlert from '@/components/AppAlert.vue'

const route = useRoute()
const files = ref<FileMeta[]>([])
const search = ref('')
const fileInput = ref<HTMLInputElement | null>(null)
const message = ref('')
const actionError = ref('')
const loadError = ref<{ message: string; kind: ApiError['kind']; retryable: boolean } | null>(null)
const loading = ref(false)
const highlightedId = Number(route.query.file ?? 0)

const filtered = computed(() =>
  files.value.filter(f => f.name.toLowerCase().includes(search.value.trim().toLowerCase())),
)

function formatSize(bytes: number) {
  if (bytes < 1024) return `${bytes} Б`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} КБ`
  return `${(bytes / (1024 * 1024)).toFixed(1)} МБ`
}
function formatDate(v: string) { return new Date(v).toLocaleString('ru-RU') }

function setLoadError(e: unknown) {
  if (e instanceof ApiError) loadError.value = { message: e.message, kind: e.kind, retryable: e.retryable }
  else { loadError.value = { message: 'Что-то пошло не так. Попробуйте ещё раз.', kind: 'unknown', retryable: true }; console.error(e) }
}

function setActionError(e: unknown) {
  if (e instanceof ApiError) actionError.value = e.message
  else { actionError.value = 'Не удалось выполнить действие. Попробуйте ещё раз.'; console.error(e) }
}

async function load() {
  loading.value = true
  loadError.value = null
  try {
    files.value = await educationApi.listFiles()
  } catch (e) { setLoadError(e) } finally { loading.value = false }
}

async function downloadFile(id: number) {
  actionError.value = ''
  try {
    const blob = await educationApi.downloadFile(id)
    const meta = files.value.find(f => f.id === id)
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = meta?.name ?? `file-${id}`
    link.click()
    URL.revokeObjectURL(url)
  } catch (e) { setActionError(e) }
}

async function uploadFiles(event: Event) {
  const input = event.target as HTMLInputElement
  const selected = Array.from(input.files ?? [])
  message.value = ''
  actionError.value = ''
  if (!selected.length) return
  try {
    for (const file of selected) await educationApi.uploadFile(file)
    message.value = `Загружено: ${selected.length}.`
    await load()
  } catch (e) { setActionError(e) } finally { input.value = '' }
}

onMounted(load)
</script>

<template>
  <main class="min-w-0 space-y-6">
    <div class="flex flex-wrap items-start justify-between gap-4">
      <div>
        <p class="text-sm font-medium text-sky-800">Образование</p>
        <h1 class="mt-2 text-3xl font-bold text-slate-900">Файлы</h1>
        <p class="mt-2 text-sm text-slate-500">Просмотр, импорт и скачивание файлов.</p>
      </div>
      <Button @click="fileInput?.click()"><Upload class="mr-2 h-4 w-4" /> Загрузить файлы</Button>
      <input ref="fileInput" type="file" multiple class="hidden" @change="uploadFiles" />
    </div>

    <AppAlert
      v-if="loadError"
      :kind="loadError.kind === 'offline' ? 'offline' : 'server'"
      :title="loadError.kind === 'offline' ? 'Проблемы с соединением' : 'Не удалось загрузить данные'"
      :message="loadError.message"
      :retryable="loadError.retryable"
      @retry="load"
    />
    <AppAlert v-if="message" kind="warning" :message="message" />
    <AppAlert v-if="actionError" kind="warning" :message="actionError" />

    <section class="grid grid-cols-1 gap-4 sm:grid-cols-2">
      <Card>
        <CardHeader class="flex flex-row items-center justify-between space-y-0 pb-3">
          <p class="text-sm font-medium text-slate-500">Всего файлов</p>
          <div class="rounded-xl bg-sky-50 p-3 text-sky-900"><FolderOpen class="h-5 w-5" /></div>
        </CardHeader>
        <CardContent><p class="text-3xl font-bold text-slate-900">{{ files.length }}</p></CardContent>
      </Card>
      <Card>
        <CardHeader class="flex flex-row items-center justify-between space-y-0 pb-3">
          <p class="text-sm font-medium text-slate-500">Общий размер</p>
          <div class="rounded-xl bg-sky-50 p-3 text-sky-900"><File class="h-5 w-5" /></div>
        </CardHeader>
        <CardContent>
          <p class="text-3xl font-bold text-slate-900">{{ formatSize(files.reduce((t, f) => t + f.size_bytes, 0)) }}</p>
        </CardContent>
      </Card>
    </section>

    <Card>
      <CardHeader class="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <CardTitle>Хранилище файлов</CardTitle>
          <p class="mt-1 text-sm text-slate-500">Найдено: {{ filtered.length }}</p>
        </div>
        <div class="relative sm:w-64">
          <Search class="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <Input v-model="search" placeholder="Поиск по имени..." class="pl-9" />
        </div>
      </CardHeader>
      <CardContent class="p-0">
        <div class="divide-y divide-slate-100">
          <article
            v-for="file in filtered"
            :key="file.id"
            class="flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between"
            :class="highlightedId === file.id ? 'bg-sky-50' : 'hover:bg-slate-50'"
          >
            <div class="flex min-w-0 items-center gap-3">
              <div class="rounded-xl bg-sky-50 p-3 text-sky-900"><File class="h-5 w-5" /></div>
              <div class="min-w-0">
                <p class="break-all font-semibold text-slate-900">{{ file.name }}</p>
                <div class="mt-1 flex flex-wrap items-center gap-2 text-xs text-slate-500">
                  <span>{{ file.mime_type }}</span>
                  <span class="text-slate-300">·</span>
                  <span>{{ formatSize(file.size_bytes) }}</span>
                  <Badge variant="secondary">ID {{ file.id }}</Badge>
                </div>
                <p class="mt-1 text-xs text-slate-400">{{ formatDate(file.created_at) }}</p>
              </div>
            </div>
            <Button variant="outline" @click="downloadFile(file.id)">
              <Download class="mr-1.5 h-4 w-4" /> Скачать
            </Button>
          </article>
          <p v-if="loading" class="p-8 text-center text-sm text-slate-500">Загрузка...</p>
          <p v-else-if="!loadError && filtered.length === 0" class="p-8 text-center text-sm text-slate-500">
            Файлы не найдены.
          </p>
        </div>
      </CardContent>
    </Card>
  </main>
</template>