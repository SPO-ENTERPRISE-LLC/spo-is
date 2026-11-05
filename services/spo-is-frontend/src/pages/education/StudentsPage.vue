<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { Plus, Search, Users } from 'lucide-vue-next'
import { educationApi } from '@/api/education'
import { authApi } from '@/api/auth'
import { ApiError } from '@/api/client'
import type { Student, StudentGroup } from '@/api/types'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import AppAlert from '@/components/AppAlert.vue'

const route = useRoute()
const groups = ref<StudentGroup[]>([])
const students = ref<Student[]>([])
const search = ref('')
const selectedGroup = ref(String(route.query.group ?? 'all'))
const showCreateForm = ref(false)
const formError = ref('')
const loadError = ref<{ message: string; kind: ApiError['kind']; retryable: boolean } | null>(null)
const loading = ref(false)

const newStudent = ref({ corporate_id: '', name: '', surname: '', last_name: '', group_id: '' })

const filteredStudents = computed(() => {
  const q = search.value.trim().toLowerCase()
  return students.value.filter(s => {
    const fullName = `${s.surname} ${s.name} ${s.last_name ?? ''}`.toLowerCase()
    const matchesText = !q || fullName.includes(q) || s.corporate_id.toLowerCase().includes(q)
    const matchesGroup = selectedGroup.value === 'all' || s.group_id === Number(selectedGroup.value)
    return matchesText && matchesGroup
  })
})

function groupName(id: number) { return groups.value.find(g => g.id === id)?.name ?? '—' }
function fullName(s: Student) { return `${s.surname} ${s.name} ${s.last_name ?? ''}`.trim() }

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
    ;[groups.value, students.value] = await Promise.all([educationApi.listGroups(), educationApi.listStudents()])
    if (!newStudent.value.group_id && groups.value.length) newStudent.value.group_id = String(groups.value[0].id)
  } catch (e) {
    setError(e, 'load')
  } finally {
    loading.value = false
  }
}

async function createStudent() {
  formError.value = ''
  if (!newStudent.value.corporate_id.trim() || !newStudent.value.name.trim() || !newStudent.value.surname.trim()) {
    formError.value = 'Заполните корпоративный ID, имя и фамилию.'
    return
  }
  try {
    const corporateId = newStudent.value.corporate_id.trim()
    await educationApi.createStudent({
      group_id: Number(newStudent.value.group_id),
      corporate_id: corporateId,
      name: newStudent.value.name.trim(),
      surname: newStudent.value.surname.trim(),
      last_name: newStudent.value.last_name.trim() || null,
    })
    try {
      const login = corporateId.toLowerCase()
      await authApi.createUser({ login, password: 'student', corporate_id: corporateId })
      await authApi.createSession({ login, password: 'student', provider: 'local', external_id: `${login}-local` })
    } catch (authErr) {
      console.warn('auth setup skipped:', authErr)
    }
    showCreateForm.value = false
    newStudent.value = { corporate_id: '', name: '', surname: '', last_name: '', group_id: String(groups.value[0]?.id ?? '') }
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
        <h1 class="mt-2 text-3xl font-bold text-slate-900">Студенты</h1>
        <p class="mt-2 text-sm text-slate-500">Список студентов и их учебные группы.</p>
      </div>
      <Button @click="showCreateForm = true"><Plus class="mr-2 h-4 w-4" /> Создать студента</Button>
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
      <div class="relative flex-1 sm:max-w-sm">
        <Search class="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
        <Input v-model="search" placeholder="Поиск по ФИО или corporate ID..." class="pl-10" />
      </div>
      <Select v-model="selectedGroup">
        <SelectTrigger class="w-44">
          <SelectValue placeholder="Все группы" />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="all">Все группы</SelectItem>
          <SelectItem v-for="g in groups" :key="g.id" :value="String(g.id)">{{ g.name }}</SelectItem>
        </SelectContent>
      </Select>
    </div>

    <Card>
      <CardHeader class="flex flex-row items-center justify-between space-y-0">
        <CardTitle>Студенты</CardTitle>
        <Badge variant="secondary">Найдено: {{ filteredStudents.length }}</Badge>
      </CardHeader>
      <CardContent class="p-0">
        <div class="divide-y divide-slate-100">
          <article v-for="s in filteredStudents" :key="s.id" class="flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
            <div class="flex min-w-0 items-start gap-3">
              <div class="rounded-xl bg-sky-50 p-3 text-sky-900"><Users class="h-5 w-5" /></div>
              <div class="min-w-0">
                <p class="font-semibold text-slate-900">{{ fullName(s) }}</p>
                <div class="mt-1 flex flex-wrap items-center gap-2 text-xs text-slate-500">
                  <span>Группа: {{ groupName(s.group_id) }}</span>
                  <span class="text-slate-300">·</span>
                  <span>Corporate ID: {{ s.corporate_id }}</span>
                  <Badge variant="secondary">ID {{ s.id }}</Badge>
                </div>
              </div>
            </div>
          </article>
          <p v-if="loading" class="p-8 text-center text-sm text-slate-500">Загрузка...</p>
          <p v-else-if="!loadError && filteredStudents.length === 0" class="p-8 text-center text-sm text-slate-500">
            Студенты не найдены.
          </p>
        </div>
      </CardContent>
    </Card>

    <Dialog v-model:open="showCreateForm">
      <DialogContent class="sm:max-w-xl">
        <DialogHeader>
          <DialogTitle>Новый студент</DialogTitle>
          <DialogDescription>Заполните данные и выберите группу.</DialogDescription>
        </DialogHeader>
        <form class="space-y-4" @submit.prevent="createStudent">
          <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div class="space-y-2">
              <Label for="corp-id">Корпоративный ID</Label>
              <Input id="corp-id" v-model="newStudent.corporate_id" placeholder="ST-006" />
            </div>
            <div class="space-y-2">
              <Label>Группа</Label>
              <Select v-model="newStudent.group_id">
                <SelectTrigger>
                  <SelectValue placeholder="Выберите группу" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem v-for="g in groups" :key="g.id" :value="String(g.id)">{{ g.name }}</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div class="space-y-2">
              <Label for="surname">Фамилия</Label>
              <Input id="surname" v-model="newStudent.surname" placeholder="Иванов" />
            </div>
            <div class="space-y-2">
              <Label for="name">Имя</Label>
              <Input id="name" v-model="newStudent.name" placeholder="Иван" />
            </div>
            <div class="space-y-2 sm:col-span-2">
              <Label for="last_name">Отчество (необязательно)</Label>
              <Input id="last_name" v-model="newStudent.last_name" placeholder="Сергеевич" />
            </div>
          </div>
          <p v-if="formError" class="text-sm text-red-600">{{ formError }}</p>
          <DialogFooter>
            <Button type="button" variant="outline" @click="showCreateForm = false">Отмена</Button>
            <Button type="submit">Сохранить</Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  </main>
</template>