<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import {
  GraduationCap, Users, ShieldCheck, Monitor, ArrowUpRight, BookOpen, Layers3,
  ClipboardList, FileCheck, Folder, ListChecks, RefreshCw,
} from 'lucide-vue-next'
import { educationApi } from '@/api/education'
import { authApi } from '@/api/auth'
import { ApiError } from '@/api/client'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import AppAlert from '@/components/AppAlert.vue'

interface Counters {
  groups: number | null
  students: number | null
  subjects: number | null
  works: number | null
  tasks: number | null
  files: number | null
  submissions: number | null
  users: number | null
  providers: number | null
  sessions: number | null
}

const counters = ref<Counters>({
  groups: null, students: null, subjects: null, works: null, tasks: null,
  files: null, submissions: null, users: null, providers: null, sessions: null,
})

const loading = ref(false)
const error = ref<{ message: string; kind: ApiError['kind']; retryable: boolean } | null>(null)

const sections = [
  { title: 'Учебные группы', description: 'Управление учебными группами', icon: GraduationCap, to: '/education/groups', label: 'Образование' },
  { title: 'Студенты', description: 'Список студентов и их группы', icon: Users, to: '/education/students', label: 'Образование' },
  { title: 'Предметы', description: 'Учебные дисциплины и работы', icon: BookOpen, to: '/education/subjects', label: 'Образование' },
  { title: 'Задания', description: 'Назначение работ группам', icon: ListChecks, to: '/education/tasks', label: 'Образование' },
  { title: 'Пользователи', description: 'Учётные записи и активность', icon: Users, to: '/auth/users', label: 'Авторизация' },
  { title: 'Провайдеры', description: 'Провайдеры авторизации', icon: ShieldCheck, to: '/auth/providers', label: 'Авторизация' },
  { title: 'Сессии', description: 'Активные и отозванные сессии', icon: Monitor, to: '/auth/sessions', label: 'Авторизация' },
  { title: 'Файлы', description: 'Хранилище работ и сдач', icon: Folder, to: '/education/files', label: 'Образование' },
]

const educationCounters = computed(() => [
  { label: 'Группы', value: counters.value.groups, icon: GraduationCap, to: '/education/groups' },
  { label: 'Студенты', value: counters.value.students, icon: Users, to: '/education/students' },
  { label: 'Предметы', value: counters.value.subjects, icon: BookOpen, to: '/education/subjects' },
  { label: 'Работы', value: counters.value.works, icon: ClipboardList, to: '/education/works' },
  { label: 'Задания', value: counters.value.tasks, icon: ListChecks, to: '/education/tasks' },
  { label: 'Сдачи', value: counters.value.submissions, icon: FileCheck, to: '/education/submissions' },
])

const authCounters = computed(() => [
  { label: 'Пользователи', value: counters.value.users, icon: Users, to: '/auth/users' },
  { label: 'Провайдеры', value: counters.value.providers, icon: ShieldCheck, to: '/auth/providers' },
  { label: 'Сессии', value: counters.value.sessions, icon: Monitor, to: '/auth/sessions' },
])

function setError(e: unknown) {
  if (e instanceof ApiError) error.value = { message: e.message, kind: e.kind, retryable: e.retryable }
  else {
    error.value = { message: 'Что-то пошло не так. Попробуйте ещё раз.', kind: 'unknown', retryable: true }
    console.error('[Dashboard] unexpected error', e)
  }
}

async function load() {
  loading.value = true
  error.value = null
  try {
    const [groups, students, subjects, works, tasks, files, submissions] = await Promise.all([
      educationApi.listGroups(), educationApi.listStudents(), educationApi.listSubjects(),
      educationApi.listWorks(), educationApi.listTasks(), educationApi.listFiles(), educationApi.listSubmissions(),
    ])
    counters.value.groups = groups.length
    counters.value.students = students.length
    counters.value.subjects = subjects.length
    counters.value.works = works.length
    counters.value.tasks = tasks.length
    counters.value.files = files.length
    counters.value.submissions = submissions.length
  } catch (e) {
    setError(e)
  }
  try {
    const [users, providers, sessions] = await Promise.all([
      authApi.listUsers(), authApi.listProviders(), Promise.resolve(authApi.listSessions()),
    ])
    counters.value.users = users.length
    counters.value.providers = providers.length
    counters.value.sessions = sessions.length
  } catch (e) {
    if (!error.value) setError(e)
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<template>
  <div class="mx-auto w-full max-w-7xl space-y-8">
    <div class="flex flex-wrap items-start justify-between gap-4">
      <div>
        <p class="text-sm font-medium text-sky-800">SPO-IS / Главная</p>
        <h1 class="mt-2 text-3xl font-bold tracking-tight text-slate-900">Обзор системы</h1>
        <p class="mt-2 max-w-2xl text-sm text-slate-500">
          Управление образовательной системой и авторизацией в одном месте.
        </p>
      </div>
      <Button variant="outline" :disabled="loading" @click="load">
        <RefreshCw :class="['mr-2 h-4 w-4', loading && 'animate-spin']" />
        Обновить
      </Button>
    </div>

    <AppAlert
      v-if="error"
      :kind="error.kind === 'offline' ? 'offline' : error.kind === 'unauthorized' ? 'auth' : 'server'"
      :title="error.kind === 'offline' ? 'Проблемы с соединением' : 'Не удалось загрузить данные'"
      :message="error.message"
      :retryable="error.retryable"
      @retry="load"
    />

    <section class="relative overflow-hidden rounded-2xl bg-sky-900 p-7 text-white shadow-sm sm:p-9">
      <div class="relative z-10 max-w-2xl">
        <h2 class="text-2xl font-bold leading-tight tracking-tight sm:text-3xl">Добро пожаловать в SPO-IS</h2>
        <p class="mt-3 max-w-xl text-sm leading-6 text-sky-100">
          Выберите нужный раздел, чтобы перейти к управлению данными системы.
        </p>
      </div>
      <div class="pointer-events-none absolute -right-10 -top-16 h-64 w-64 rounded-full border border-white/10" />
      <div class="pointer-events-none absolute -right-2 -top-8 h-48 w-48 rounded-full border border-white/10" />
      <GraduationCap :size="110" :stroke-width="1" class="pointer-events-none absolute bottom-4 right-8 hidden text-white/10 sm:block" />
    </section>

    <section class="grid grid-cols-1 gap-5 lg:grid-cols-2">
      <Card>
        <CardHeader class="flex flex-row items-center justify-between space-y-0 pb-4">
          <div class="flex items-center gap-3">
            <div class="flex h-9 w-9 items-center justify-center rounded-lg bg-sky-50 text-sky-900">
              <BookOpen class="h-4 w-4" />
            </div>
            <div>
              <CardTitle class="text-base">Образование</CardTitle>
              <CardDescription>Сводка по учебному модулю</CardDescription>
            </div>
          </div>
          <RouterLink to="/education/groups" class="text-xs font-semibold text-sky-800 hover:text-sky-950">
            Перейти →
          </RouterLink>
        </CardHeader>
        <CardContent class="grid grid-cols-2 gap-3 sm:grid-cols-3">
          <RouterLink
            v-for="item in educationCounters"
            :key="item.label"
            :to="item.to"
            class="group rounded-lg border border-slate-200 p-3 transition-colors hover:border-sky-300 hover:bg-slate-50"
          >
            <div class="flex items-center gap-2 text-slate-500">
              <component :is="item.icon" class="h-3.5 w-3.5" />
              <span class="text-xs font-medium">{{ item.label }}</span>
            </div>
            <p class="mt-2 text-2xl font-bold leading-none text-slate-900">
              <span v-if="loading" class="inline-block h-6 w-10 animate-pulse rounded bg-slate-200" />
              <span v-else-if="item.value === null" class="text-base font-medium text-slate-400">—</span>
              <span v-else>{{ item.value }}</span>
            </p>
          </RouterLink>
        </CardContent>
      </Card>

      <Card>
        <CardHeader class="flex flex-row items-center justify-between space-y-0 pb-4">
          <div class="flex items-center gap-3">
            <div class="flex h-9 w-9 items-center justify-center rounded-lg bg-sky-50 text-sky-900">
              <Layers3 class="h-4 w-4" />
            </div>
            <div>
              <CardTitle class="text-base">Авторизация</CardTitle>
              <CardDescription>Пользователи и доступы</CardDescription>
            </div>
          </div>
          <RouterLink to="/auth/users" class="text-xs font-semibold text-sky-800 hover:text-sky-950">
            Перейти →
          </RouterLink>
        </CardHeader>
        <CardContent class="grid grid-cols-2 gap-3 sm:grid-cols-3">
          <RouterLink
            v-for="item in authCounters"
            :key="item.label"
            :to="item.to"
            class="group rounded-lg border border-slate-200 p-3 transition-colors hover:border-sky-300 hover:bg-slate-50"
          >
            <div class="flex items-center gap-2 text-slate-500">
              <component :is="item.icon" class="h-3.5 w-3.5" />
              <span class="text-xs font-medium">{{ item.label }}</span>
            </div>
            <p class="mt-2 text-2xl font-bold leading-none text-slate-900">
              <span v-if="loading" class="inline-block h-6 w-10 animate-pulse rounded bg-slate-200" />
              <span v-else-if="item.value === null" class="text-base font-medium text-slate-400">—</span>
              <span v-else>{{ item.value }}</span>
            </p>
          </RouterLink>
        </CardContent>
      </Card>
    </section>

    <section>
      <div class="mb-5 flex items-end justify-between gap-4">
        <div>
          <h2 class="text-lg font-bold tracking-tight text-slate-900">Разделы системы</h2>
          <p class="mt-1 text-sm text-slate-500">Быстрый доступ к основным функциям</p>
        </div>
        <Badge variant="outline">{{ sections.length }} разделов</Badge>
      </div>

      <div class="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <RouterLink
          v-for="section in sections"
          :key="section.to"
          :to="section.to"
          class="group"
        >
          <Card class="flex h-full min-h-52 flex-col transition-all duration-200 hover:-translate-y-1 hover:border-sky-300 hover:shadow-md">
            <CardHeader class="flex flex-row items-start justify-between space-y-0 pb-3">
              <div class="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-sky-50 text-sky-900 transition-colors group-hover:bg-sky-900 group-hover:text-white">
                <component :is="section.icon" class="h-5 w-5" :stroke-width="1.8" />
              </div>
              <ArrowUpRight class="h-5 w-5 text-slate-400 transition-colors group-hover:text-sky-900" />
            </CardHeader>
            <CardContent class="flex flex-1 flex-col">
              <Badge variant="secondary" class="mb-2 w-fit">{{ section.label }}</Badge>
              <CardTitle class="text-base">{{ section.title }}</CardTitle>
              <CardDescription class="mt-2 flex-1">{{ section.description }}</CardDescription>
              <div class="mt-4 flex items-center gap-2 text-sm font-semibold text-sky-900">
                Открыть раздел
                <span class="transition-transform group-hover:translate-x-1">→</span>
              </div>
            </CardContent>
          </Card>
        </RouterLink>
      </div>
    </section>

    <footer class="border-t border-slate-200 pt-5">
      <p class="text-xs text-slate-400">SPO-IS · Панель администрирования</p>
    </footer>
  </div>
</template>