<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ListChecks, Plus } from 'lucide-vue-next'
import { educationApi } from '@/api/education'
import { ApiError } from '@/api/client'
import type { StudentGroup, Task, Work } from '@/api/types'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import AppAlert from '@/components/AppAlert.vue'

const route = useRoute()
const router = useRouter()
const tasks = ref<Task[]>([])
const groups = ref<StudentGroup[]>([])
const works = ref<Work[]>([])
const selectedGroup = ref(String(route.query.group ?? 'all'))
const selectedWork = ref(String(route.query.work ?? 'all'))
const showForm = ref(false)
const workId = ref('')
const groupId = ref('')
const startsAt = ref('')
const endsAt = ref('')
const formError = ref('')
const loadError = ref<{ message: string; kind: ApiError['kind']; retryable: boolean } | null>(null)
const loading = ref(false)

const filtered = computed(() => tasks.value.filter(t =>
  (selectedGroup.value === 'all' || t.group_id === Number(selectedGroup.value)) &&
  (selectedWork.value === 'all' || t.work_id === Number(selectedWork.value)),
))

function workName(id: number) { return works.value.find(w => w.id === id)?.title ?? '—' }
function groupName(id: number) { return groups.value.find(g => g.id === id)?.name ?? '—' }

function setError(e: unknown, target: 'load' | 'form') {
  if (e instanceof ApiError) {
    if (target === 'load') loadError.value = { message: e.message, kind: e.kind, retryable: e.retryable }
    else formError.value = e.message
  } else {
    const msg = 'Что-то пошло не так. Попробуйте ещё раз.'
    if (target === 'load') loadError.value = { message: msg, kind: 'unknown', retryable: true }
    else formError.value = msg
    console.error(e)
  }
}

async function load() {
  loading.value = true
  loadError.value = null
  try {
    ;[tasks.value, groups.value, works.value] = await Promise.all([
      educationApi.listTasks(), educationApi.listGroups(), educationApi.listWorks(),
    ])
    if (!workId.value && works.value.length) workId.value = String(works.value[0].id)
    if (!groupId.value && groups.value.length) groupId.value = String(groups.value[0].id)
  } catch (e) {
    setError(e, 'load')
  } finally {
    loading.value = false
  }
}

async function createTask() {
  formError.value = ''
  if (startsAt.value && endsAt.value && endsAt.value < startsAt.value) {
    formError.value = 'Дата окончания должна быть позже даты начала.'
    return
  }
  try {
    await educationApi.createTask({
      work_id: Number(workId.value),
      group_id: Number(groupId.value),
      starts_at: startsAt.value ? new Date(startsAt.value).toISOString() : null,
      ends_at: endsAt.value ? new Date(endsAt.value).toISOString() : null,
    })
    showForm.value = false
    await load()
  } catch (e) {
    setError(e, 'form')
  }
}

onMounted(load)
</script>

<template>
  <main class="min-w-0 space-y-6">
    <div class="flex flex-wrap items-start justify-between gap-4">
      <div>
        <p class="text-sm font-medium text-sky-800">Образование</p>
        <h1 class="mt-2 text-3xl font-bold text-slate-900">Задания</h1>
        <p class="mt-2 text-sm text-slate-500">Назначение работ учебным группам.</p>
      </div>
      <Button @click="showForm = true"><Plus class="mr-2 h-4 w-4" /> Создать задание</Button>
    </div>

    <AppAlert
      v-if="loadError"
      :kind="loadError.kind === 'offline' ? 'offline' : 'server'"
      :title="loadError.kind === 'offline' ? 'Проблемы с соединением' : 'Не удалось загрузить данные'"
      :message="loadError.message"
      :retryable="loadError.retryable"
      @retry="load"
    />

    <div class="flex flex-wrap gap-3">
      <Select v-model="selectedGroup">
        <SelectTrigger class="w-44"><SelectValue placeholder="Все группы" /></SelectTrigger>
        <SelectContent>
          <SelectItem value="all">Все группы</SelectItem>
          <SelectItem v-for="g in groups" :key="g.id" :value="String(g.id)">{{ g.name }}</SelectItem>
        </SelectContent>
      </Select>
      <Select v-model="selectedWork">
        <SelectTrigger class="w-56"><SelectValue placeholder="Все работы" /></SelectTrigger>
        <SelectContent>
          <SelectItem value="all">Все работы</SelectItem>
          <SelectItem v-for="w in works" :key="w.id" :value="String(w.id)">{{ w.title }}</SelectItem>
        </SelectContent>
      </Select>
    </div>

    <Card>
      <CardHeader>
        <CardTitle>Задания</CardTitle>
      </CardHeader>
      <CardContent class="p-0">
        <div class="divide-y divide-slate-100">
          <article v-for="task in filtered" :key="task.id" class="flex flex-col justify-between gap-4 p-5 sm:flex-row sm:items-center">
            <div class="flex items-start gap-3">
              <div class="rounded-xl bg-sky-50 p-3 text-sky-900"><ListChecks class="h-5 w-5" /></div>
              <div>
                <h3 class="font-semibold text-slate-900">{{ workName(task.work_id) }}</h3>
                <p class="mt-1 text-sm text-slate-500">Группа: {{ groupName(task.group_id) }}</p>
                <div class="mt-1 flex flex-wrap items-center gap-2">
                  <Badge variant="secondary">ID {{ task.id }}</Badge>
                  <span v-if="task.ends_at" class="text-xs text-slate-500">
                    До: {{ new Date(task.ends_at).toLocaleString('ru-RU') }}
                  </span>
                </div>
              </div>
            </div>
            <Button variant="outline" @click="router.push({ path: '/education/submissions', query: { task: task.id } })">
              Посмотреть сдачи
            </Button>
          </article>
          <p v-if="loading" class="p-8 text-center text-sm text-slate-500">Загрузка...</p>
          <p v-else-if="!loadError && filtered.length === 0" class="p-8 text-center text-sm text-slate-500">
            Задания не найдены.
          </p>
        </div>
      </CardContent>
    </Card>

    <Dialog v-model:open="showForm">
      <DialogContent class="sm:max-w-xl">
        <DialogHeader>
          <DialogTitle>Новое задание</DialogTitle>
          <DialogDescription>Выберите работу и группу, укажите сроки.</DialogDescription>
        </DialogHeader>
        <form class="space-y-4" @submit.prevent="createTask">
          <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div class="space-y-2">
              <Label>Учебная работа</Label>
              <Select v-model="workId">
                <SelectTrigger><SelectValue placeholder="Выберите работу" /></SelectTrigger>
                <SelectContent>
                  <SelectItem v-for="w in works" :key="w.id" :value="String(w.id)">{{ w.title }}</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div class="space-y-2">
              <Label>Группа</Label>
              <Select v-model="groupId">
                <SelectTrigger><SelectValue placeholder="Выберите группу" /></SelectTrigger>
                <SelectContent>
                  <SelectItem v-for="g in groups" :key="g.id" :value="String(g.id)">{{ g.name }}</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div class="space-y-2">
              <Label for="starts-at">Начало (необязательно)</Label>
              <Input id="starts-at" v-model="startsAt" type="datetime-local" />
            </div>
            <div class="space-y-2">
              <Label for="ends-at">Окончание (необязательно)</Label>
              <Input id="ends-at" v-model="endsAt" type="datetime-local" />
            </div>
          </div>
          <p v-if="formError" class="text-sm text-red-600">{{ formError }}</p>
          <DialogFooter>
            <Button type="button" variant="outline" @click="showForm = false">Отмена</Button>
            <Button type="submit">Сохранить</Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  </main>
</template>