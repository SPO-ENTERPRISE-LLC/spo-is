<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { Plus, Search, Users, ClipboardList } from 'lucide-vue-next'
import { educationApi } from '@/api/education'
import { ApiError } from '@/api/client'
import type { StudentGroup, Student, Task } from '@/api/types'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import AppAlert from '@/components/AppAlert.vue'

const router = useRouter()
const groups = ref<StudentGroup[]>([])
const students = ref<Student[]>([])
const tasks = ref<Task[]>([])
const search = ref('')
const newName = ref('')
const showForm = ref(false)
const formError = ref('')
const loadError = ref<{ message: string; kind: ApiError['kind']; retryable: boolean } | null>(null)
const loading = ref(false)

const filtered = computed(() => groups.value.filter(g => g.name.toLowerCase().includes(search.value.toLowerCase())))

function studentsCount(gid: number) { return students.value.filter(s => s.group_id === gid).length }
function tasksCount(gid: number) { return tasks.value.filter(t => t.group_id === gid).length }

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
    ;[groups.value, students.value, tasks.value] = await Promise.all([
      educationApi.listGroups(), educationApi.listStudents(), educationApi.listTasks(),
    ])
  } catch (e) {
    setError(e, 'load')
  } finally {
    loading.value = false
  }
}

async function createGroup() {
  formError.value = ''
  const name = newName.value.trim()
  if (!name) { formError.value = 'Введите название группы.'; return }
  if (groups.value.some(g => g.name.toLowerCase() === name.toLowerCase())) {
    formError.value = 'Такая группа уже существует.'
    return
  }
  try {
    await educationApi.createGroup(name)
    newName.value = ''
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
        <h1 class="mt-2 text-3xl font-bold text-slate-900">Учебные группы</h1>
        <p class="mt-2 text-sm text-slate-500">Группы, студенты и задания.</p>
      </div>
      <Button @click="showForm = true"><Plus class="mr-2 h-4 w-4" /> Создать группу</Button>
    </div>

    <AppAlert
      v-if="loadError"
      :kind="loadError.kind === 'offline' ? 'offline' : 'server'"
      :title="loadError.kind === 'offline' ? 'Проблемы с соединением' : 'Не удалось загрузить данные'"
      :message="loadError.message"
      :retryable="loadError.retryable"
      @retry="load"
    />

    <div class="relative sm:max-w-md">
      <Search class="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
      <Input v-model="search" placeholder="Поиск группы..." class="pl-10" />
    </div>

    <div class="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
      <Card v-for="group in filtered" :key="group.id">
        <CardHeader class="flex flex-row items-start justify-between space-y-0 pb-3">
          <div class="flex h-11 w-11 items-center justify-center rounded-xl bg-sky-50 text-sky-900">
            <Users class="h-5 w-5" />
          </div>
          <Badge variant="secondary">ID {{ group.id }}</Badge>
        </CardHeader>
        <CardContent class="space-y-4">
          <div>
            <CardTitle class="text-lg">{{ group.name }}</CardTitle>
            <CardDescription class="mt-1">
              {{ studentsCount(group.id) }} студентов · {{ tasksCount(group.id) }} заданий
            </CardDescription>
          </div>
          <div class="flex flex-wrap gap-2">
            <Button variant="outline" size="sm" @click="router.push({ path: '/education/students', query: { group: group.id } })">
              <Users class="mr-1.5 h-3.5 w-3.5" /> Студенты
            </Button>
            <Button size="sm" @click="router.push({ path: '/education/tasks', query: { group: group.id } })">
              <ClipboardList class="mr-1.5 h-3.5 w-3.5" /> Задания
            </Button>
          </div>
        </CardContent>
      </Card>
      <p v-if="loading" class="text-sm text-slate-500">Загрузка...</p>
      <p v-else-if="!loadError && filtered.length === 0" class="text-sm text-slate-500">Группы не найдены.</p>
    </div>

    <Dialog v-model:open="showForm">
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Новая группа</DialogTitle>
          <DialogDescription>Введите название учебной группы.</DialogDescription>
        </DialogHeader>
        <form class="space-y-4" @submit.prevent="createGroup">
          <div class="space-y-2">
            <Label for="group-name">Название</Label>
            <Input id="group-name" v-model="newName" placeholder="Например, ИС-23" />
            <p v-if="formError" class="text-sm text-red-600">{{ formError }}</p>
          </div>
          <DialogFooter>
            <Button type="button" variant="outline" @click="showForm = false">Отмена</Button>
            <Button type="submit">Сохранить</Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  </main>
</template>