<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Download, FileCheck, FolderOpen } from 'lucide-vue-next'
import JSZip from 'jszip'
import { educationApi } from '@/api/education'
import { ApiError } from '@/api/client'
import type { Student, StudentGroup, Task, Work, Subject, Submission, FileMeta } from '@/api/types'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Checkbox } from '@/components/ui/checkbox'
import { Label } from '@/components/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import AppAlert from '@/components/AppAlert.vue'

const route = useRoute()
const router = useRouter()

const submissions = ref<Submission[]>([])
const students = ref<Student[]>([])
const groups = ref<StudentGroup[]>([])
const tasks = ref<Task[]>([])
const works = ref<Work[]>([])
const subjects = ref<Subject[]>([])
const files = ref<FileMeta[]>([])
const selected = ref<number[]>([])
const loadError = ref<{ message: string; kind: ApiError['kind']; retryable: boolean } | null>(null)
const actionError = ref('')
const loading = ref(false)

const groupFilter = ref('all')
const subjectFilter = ref('all')
const taskFilter = ref(String(route.query.task ?? 'all'))

function studentName(id: number) {
  const s = students.value.find(x => x.id === id)
  return s ? `${s.surname} ${s.name} ${s.last_name ?? ''}`.trim() : `Студент #${id}`
}
function groupIdForTask(tid: number) { return tasks.value.find(t => t.id === tid)?.group_id }
function subjectIdForTask(tid: number) {
  const task = tasks.value.find(t => t.id === tid)
  return works.value.find(w => w.id === task?.work_id)?.subject_id
}
function taskName(id: number) {
  const task = tasks.value.find(t => t.id === id)
  return task ? works.value.find(w => w.id === task.work_id)?.title ?? `Задание #${id}` : `Задание #${id}`
}
function fileName(id: number) { return files.value.find(f => f.id === id)?.name ?? `Файл #${id}` }
function subjectName(id: number | undefined) { return subjects.value.find(s => s.id === id)?.name ?? '—' }

const filtered = computed(() => submissions.value.filter(s =>
  (groupFilter.value === 'all' || groupIdForTask(s.task_id) === Number(groupFilter.value)) &&
  (subjectFilter.value === 'all' || subjectIdForTask(s.task_id) === Number(subjectFilter.value)) &&
  (taskFilter.value === 'all' || s.task_id === Number(taskFilter.value)),
))

function toggle(id: number, checked: boolean) {
  selected.value = checked ? [...selected.value, id] : selected.value.filter(v => v !== id)
}

function setLoadError(e: unknown) {
  if (e instanceof ApiError) loadError.value = { message: e.message, kind: e.kind, retryable: e.retryable }
  else {
    loadError.value = { message: 'Что-то пошло не так. Попробуйте ещё раз.', kind: 'unknown', retryable: true }
    console.error(e)
  }
}

function setActionError(e: unknown) {
  if (e instanceof ApiError) actionError.value = e.message
  else { actionError.value = 'Не удалось выполнить действие. Попробуйте ещё раз.'; console.error(e) }
}

async function downloadFile(fileId: number) {
  actionError.value = ''
  try {
    const blob = await educationApi.downloadFile(fileId)
    const meta = files.value.find(f => f.id === fileId)
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = meta?.name ?? `file-${fileId}`
    link.click()
    URL.revokeObjectURL(url)
  } catch (e) { setActionError(e) }
}

async function exportZip() {
  actionError.value = ''
  const chosen = filtered.value.filter(s => selected.value.includes(s.id))
  if (!chosen.length) { actionError.value = 'Сначала отметьте сдачи для экспорта.'; return }
  const zip = new JSZip()
  try {
    for (const sub of chosen) {
      const blob = await educationApi.downloadFile(sub.file_id)
      const meta = files.value.find(f => f.id === sub.file_id)
      const student = studentName(sub.student_id).replace(/[\\/:*?"<>|]/g, '_')
      const filename = meta?.name ?? `file-${sub.file_id}`
      zip.file(`${taskName(sub.task_id)}/${student}_${filename}`, blob)
    }
    const blob = await zip.generateAsync({ type: 'blob' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = 'spo-is-submissions.zip'
    link.click()
    URL.revokeObjectURL(url)
  } catch (e) { setActionError(e) }
}

async function load() {
  loading.value = true
  loadError.value = null
  try {
    ;[submissions.value, students.value, groups.value, tasks.value, works.value, subjects.value, files.value] = await Promise.all([
      educationApi.listSubmissions(), educationApi.listStudents(), educationApi.listGroups(),
      educationApi.listTasks(), educationApi.listWorks(), educationApi.listSubjects(), educationApi.listFiles(),
    ])
  } catch (e) {
    setLoadError(e)
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<template>
  <main class="min-w-0 space-y-6">
    <div class="flex flex-wrap items-start justify-between gap-4">
      <div>
        <p class="text-sm font-medium text-sky-800">Образование</p>
        <h1 class="mt-2 text-3xl font-bold text-slate-900">Сдачи заданий</h1>
        <p class="mt-2 text-sm text-slate-500">Работы студентов, фильтрация и экспорт файлов.</p>
      </div>
      <Button @click="exportZip">
        <Download class="mr-2 h-4 w-4" /> Скачать ZIP ({{ selected.length }})
      </Button>
    </div>

    <AppAlert
      v-if="loadError"
      :kind="loadError.kind === 'offline' ? 'offline' : 'server'"
      :title="loadError.kind === 'offline' ? 'Проблемы с соединением' : 'Не удалось загрузить данные'"
      :message="loadError.message"
      :retryable="loadError.retryable"
      @retry="load"
    />
    <AppAlert v-if="actionError" kind="warning" :message="actionError" />

    <section class="grid grid-cols-1 gap-3 sm:grid-cols-3">
      <div class="space-y-2">
        <Label class="text-sm text-slate-600">Группа</Label>
        <Select v-model="groupFilter">
          <SelectTrigger><SelectValue placeholder="Все группы" /></SelectTrigger>
          <SelectContent>
            <SelectItem value="all">Все группы</SelectItem>
            <SelectItem v-for="g in groups" :key="g.id" :value="String(g.id)">{{ g.name }}</SelectItem>
          </SelectContent>
        </Select>
      </div>
      <div class="space-y-2">
        <Label class="text-sm text-slate-600">Предмет</Label>
        <Select v-model="subjectFilter">
          <SelectTrigger><SelectValue placeholder="Все предметы" /></SelectTrigger>
          <SelectContent>
            <SelectItem value="all">Все предметы</SelectItem>
            <SelectItem v-for="s in subjects" :key="s.id" :value="String(s.id)">{{ s.name }}</SelectItem>
          </SelectContent>
        </Select>
      </div>
      <div class="space-y-2">
        <Label class="text-sm text-slate-600">Задание</Label>
        <Select v-model="taskFilter">
          <SelectTrigger><SelectValue placeholder="Все задания" /></SelectTrigger>
          <SelectContent>
            <SelectItem value="all">Все задания</SelectItem>
            <SelectItem v-for="t in tasks" :key="t.id" :value="String(t.id)">{{ taskName(t.id) }}</SelectItem>
          </SelectContent>
        </Select>
      </div>
    </section>

    <Card>
      <CardHeader class="flex flex-row items-center justify-between space-y-0">
        <div>
          <CardTitle>Полученные работы</CardTitle>
          <p class="mt-1 text-sm text-slate-500">Записей: {{ filtered.length }}</p>
        </div>
        <Button variant="ghost" size="sm" @click="selected = filtered.map(s => s.id)">Выбрать все</Button>
      </CardHeader>
      <CardContent class="p-0">
        <div class="divide-y divide-slate-100">
          <article v-for="sub in filtered" :key="sub.id" class="flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
            <div class="flex min-w-0 items-start gap-3">
              <Checkbox
                class="mt-1"
                :model-value="selected.includes(sub.id)"
                @update:model-value="(v: boolean | 'indeterminate') => toggle(sub.id, v === true)"
              />
              <div class="rounded-xl bg-sky-50 p-3 text-sky-900"><FileCheck class="h-5 w-5" /></div>
              <div class="min-w-0">
                <p class="font-semibold text-slate-900">{{ studentName(sub.student_id) }}</p>
                <p class="mt-1 text-sm text-slate-600">{{ taskName(sub.task_id) }}</p>
                <p class="mt-1 text-xs text-slate-500">
                  {{ subjectName(subjectIdForTask(sub.task_id)) }} ·
                  {{ groups.find(g => g.id === groupIdForTask(sub.task_id))?.name ?? '—' }}
                </p>
                <Button variant="link" class="mt-1 h-auto justify-start p-0" @click="router.push({ path: '/education/files', query: { file: sub.file_id } })">
                  <FolderOpen class="mr-1.5 h-3.5 w-3.5" /> {{ fileName(sub.file_id) }}
                </Button>
              </div>
            </div>
            <Button variant="outline" class="self-start sm:self-center" @click="downloadFile(sub.file_id)">
              Скачать файл
            </Button>
          </article>
          <p v-if="loading" class="p-8 text-center text-sm text-slate-500">Загрузка...</p>
          <p v-else-if="!loadError && filtered.length === 0" class="p-8 text-center text-sm text-slate-500">
            Сдач по выбранным фильтрам нет.
          </p>
        </div>
      </CardContent>
    </Card>
  </main>
</template>