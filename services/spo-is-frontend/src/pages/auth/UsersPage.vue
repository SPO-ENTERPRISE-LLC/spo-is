<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { Plus, UserX, Users } from 'lucide-vue-next'
import { authApi } from '@/api/auth'
import { educationApi } from '@/api/education'
import { ApiError } from '@/api/client'
import type { UserResponse, Student } from '@/api/types'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import AppAlert from '@/components/AppAlert.vue'

const users = ref<UserResponse[]>([])
const students = ref<Student[]>([])
const showForm = ref(false)
const login = ref('')
const password = ref('')
const corporateId = ref('')
const formError = ref('')
const actionError = ref('')
const loadError = ref<{ message: string; kind: ApiError['kind']; retryable: boolean } | null>(null)
const loading = ref(false)

function studentNameByCorporateId(value: string | null) {
  if (!value) return ''
  const s = students.value.find(x => x.corporate_id.toLowerCase() === value.toLowerCase())
  return s ? `${s.surname} ${s.name} ${s.last_name ?? ''}`.trim() : ''
}
function formatDate(v: string) { return new Date(v).toLocaleString('ru-RU') }

function setError(e: unknown, target: 'load' | 'form' | 'action') {
  if (e instanceof ApiError) {
    const payload = { message: e.message, kind: e.kind, retryable: e.retryable }
    if (target === 'load') loadError.value = payload
    else if (target === 'form') formError.value = e.message
    else actionError.value = e.message
  } else {
    console.error(e)
    const msg = 'Что-то пошло не так. Попробуйте ещё раз.'
    if (target === 'load') loadError.value = { message: msg, kind: 'unknown', retryable: true }
    else if (target === 'form') formError.value = msg
    else actionError.value = msg
  }
}

async function load() {
  loading.value = true
  loadError.value = null
  try {
    ;[users.value, students.value] = await Promise.all([authApi.listUsers(), educationApi.listStudents()])
  } catch (e) {
    setError(e, 'load')
  } finally {
    loading.value = false
  }
}

async function createUser() {
  formError.value = ''
  try {
    await authApi.createUser({
      login: login.value,
      password: password.value,
      corporate_id: corporateId.value.trim() || null,
    })
    login.value = ''
    password.value = ''
    corporateId.value = ''
    showForm.value = false
    await load()
  } catch (e) { setError(e, 'form') }
}

async function deactivateUser(id: string) {
  actionError.value = ''
  try {
    await authApi.deactivateUser(id)
    await load()
  } catch (e) { setError(e, 'action') }
}

onMounted(load)
</script>

<template>
  <main class="min-w-0 space-y-6">
    <div class="flex flex-wrap items-start justify-between gap-4">
      <div>
        <p class="text-sm font-medium text-sky-800">Авторизация</p>
        <h1 class="mt-2 text-3xl font-bold text-slate-900">Пользователи</h1>
        <p class="mt-2 text-sm text-slate-500">Учётные записи студентов.</p>
      </div>
      <Button @click="showForm = true"><Plus class="mr-2 h-4 w-4" /> Создать пользователя</Button>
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

    <Card>
      <CardHeader class="flex flex-row items-center justify-between space-y-0">
        <CardTitle>Учётные записи</CardTitle>
        <Badge variant="secondary">Всего: {{ users.length }}</Badge>
      </CardHeader>
      <CardContent class="p-0">
        <div class="divide-y divide-slate-100">
          <article v-for="u in users" :key="u.id" class="flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
            <div class="flex min-w-0 items-start gap-3">
              <div class="rounded-xl bg-sky-50 p-3 text-sky-900"><Users class="h-5 w-5" /></div>
              <div class="min-w-0">
                <p class="font-semibold text-slate-900">{{ studentNameByCorporateId(u.corporate_id) || u.login }}</p>
                <p class="mt-1 text-xs text-slate-500">
                  Логин: {{ u.login }}
                  <span v-if="u.corporate_id"> · Corporate ID: {{ u.corporate_id }}</span>
                </p>
                <p class="mt-1 text-xs text-slate-400">Создан: {{ formatDate(u.created_at) }}</p>
              </div>
            </div>
            <div class="flex items-center gap-2 self-start sm:self-center">
              <Badge :variant="u.is_active ? 'default' : 'secondary'">
                {{ u.is_active ? 'Активен' : 'Отключён' }}
              </Badge>
              <Button v-if="u.is_active" variant="outline" size="sm" @click="deactivateUser(u.id)">
                <UserX class="mr-1.5 h-3.5 w-3.5" /> Отключить
              </Button>
            </div>
          </article>
          <p v-if="loading" class="p-8 text-center text-sm text-slate-500">Загрузка...</p>
          <p v-else-if="!loadError && users.length === 0" class="p-8 text-center text-sm text-slate-500">
            Пользователей нет. Создайте первого или добавьте студента — учётка появится автоматически.
          </p>
        </div>
      </CardContent>
    </Card>

    <Dialog v-model:open="showForm">
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Новый пользователь</DialogTitle>
          <DialogDescription>Логин, пароль и corporate_id (необязательно).</DialogDescription>
        </DialogHeader>
        <form class="space-y-4" @submit.prevent="createUser">
          <div class="space-y-2">
            <Label for="login">Логин</Label>
            <Input id="login" v-model="login" placeholder="Например, st-006" />
          </div>
          <div class="space-y-2">
            <Label for="password">Пароль</Label>
            <Input id="password" v-model="password" type="password" placeholder="Пароль" />
          </div>
          <div class="space-y-2">
            <Label for="corp-id">Corporate ID (необязательно)</Label>
            <Input id="corp-id" v-model="corporateId" placeholder="Например, ST-001" />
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