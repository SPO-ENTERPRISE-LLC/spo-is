<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { BookOpen, Plus, Search } from 'lucide-vue-next'
import { educationApi } from '@/api/education'
import { ApiError } from '@/api/client'
import type { Subject, Work } from '@/api/types'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import AppAlert from '@/components/AppAlert.vue'

const router = useRouter()
const subjects = ref<Subject[]>([])
const works = ref<Work[]>([])
const search = ref('')
const name = ref('')
const formError = ref('')
const loadError = ref<{ message: string; kind: ApiError['kind']; retryable: boolean } | null>(null)
const showForm = ref(false)
const loading = ref(false)

const filtered = computed(() =>
  subjects.value.filter(s => s.name.toLowerCase().includes(search.value.toLowerCase())),
)

function worksCount(sid: number) { return works.value.filter(w => w.subject_id === sid).length }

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
    ;[subjects.value, works.value] = await Promise.all([educationApi.listSubjects(), educationApi.listWorks()])
  } catch (e) {
    setError(e, 'load')
  } finally {
    loading.value = false
  }
}

async function createSubject() {
  formError.value = ''
  const value = name.value.trim()
  if (!value) { formError.value = 'Введите название предмета.'; return }
  if (subjects.value.some(s => s.name.toLowerCase() === value.toLowerCase())) {
    formError.value = 'Такой предмет уже существует.'
    return
  }
  try {
    await educationApi.createSubject(value)
    name.value = ''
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
        <h1 class="mt-2 text-3xl font-bold text-slate-900">Предметы</h1>
        <p class="mt-2 text-sm text-slate-500">Учебные дисциплины и связанные с ними работы.</p>
      </div>
      <Button @click="showForm = true"><Plus class="mr-2 h-4 w-4" /> Добавить предмет</Button>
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
      <Input v-model="search" placeholder="Поиск предмета..." class="pl-10" />
    </div>

    <Card>
      <CardHeader>
        <CardTitle>Все предметы</CardTitle>
      </CardHeader>
      <CardContent class="p-0">
        <div class="divide-y divide-slate-100">
          <article v-for="subject in filtered" :key="subject.id" class="flex flex-col justify-between gap-4 p-5 sm:flex-row sm:items-center">
            <div class="flex items-center gap-3">
              <div class="rounded-xl bg-sky-50 p-3 text-sky-900"><BookOpen class="h-5 w-5" /></div>
              <div>
                <h3 class="font-semibold text-slate-900">{{ subject.name }}</h3>
                <div class="mt-1 flex items-center gap-2 text-sm text-slate-500">
                  <span>{{ worksCount(subject.id) }} работ</span>
                  <Badge variant="secondary">ID {{ subject.id }}</Badge>
                </div>
              </div>
            </div>
            <Button variant="outline" @click="router.push({ path: '/education/works', query: { subject: subject.id } })">
              Посмотреть работы
            </Button>
          </article>
          <p v-if="loading" class="p-8 text-center text-sm text-slate-500">Загрузка...</p>
          <p v-else-if="!loadError && filtered.length === 0" class="p-8 text-center text-sm text-slate-500">
            Предметы не найдены.
          </p>
        </div>
      </CardContent>
    </Card>

    <Dialog v-model:open="showForm">
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Новый предмет</DialogTitle>
          <DialogDescription>Введите название учебной дисциплины.</DialogDescription>
        </DialogHeader>
        <form class="space-y-4" @submit.prevent="createSubject">
          <div class="space-y-2">
            <Label for="subject-name">Название</Label>
            <Input id="subject-name" v-model="name" placeholder="Например, Математика" />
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