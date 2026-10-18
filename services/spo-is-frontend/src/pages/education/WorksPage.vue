<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ClipboardList, Plus } from 'lucide-vue-next'
import { educationApi } from '@/api/education'
import { ApiError } from '@/api/client'
import type { Subject, Work } from '@/api/types'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import AppAlert from '@/components/AppAlert.vue'

const route = useRoute()
const router = useRouter()
const works = ref<Work[]>([])
const subjects = ref<Subject[]>([])
const selectedSubject = ref(String(route.query.subject ?? 'all'))
const showForm = ref(false)
const title = ref('')
const description = ref('')
const subjectId = ref('')
const formError = ref('')
const loadError = ref<{ message: string; kind: ApiError['kind']; retryable: boolean } | null>(null)
const loading = ref(false)

const filtered = computed(() =>
  works.value.filter(w => selectedSubject.value === 'all' || w.subject_id === Number(selectedSubject.value)),
)

function subjectName(id: number) { return subjects.value.find(s => s.id === id)?.name ?? '—' }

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
    if (!subjectId.value && subjects.value.length) subjectId.value = String(subjects.value[0].id)
  } catch (e) {
    setError(e, 'load')
  } finally {
    loading.value = false
  }
}

async function createWork() {
  formError.value = ''
  if (!title.value.trim()) { formError.value = 'Введите название работы.'; return }
  try {
    await educationApi.createWork({
      subject_id: Number(subjectId.value),
      title: title.value.trim(),
      description: description.value.trim() || null,
      file_id: null,
    })
    title.value = ''
    description.value = ''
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
        <h1 class="mt-2 text-3xl font-bold text-slate-900">Учебные работы</h1>
        <p class="mt-2 text-sm text-slate-500">Материалы, из которых создаются задания.</p>
      </div>
      <Button @click="showForm = true"><Plus class="mr-2 h-4 w-4" /> Создать работу</Button>
    </div>

    <AppAlert
      v-if="loadError"
      :kind="loadError.kind === 'offline' ? 'offline' : 'server'"
      :title="loadError.kind === 'offline' ? 'Проблемы с соединением' : 'Не удалось загрузить данные'"
      :message="loadError.message"
      :retryable="loadError.retryable"
      @retry="load"
    />

    <div class="flex flex-wrap items-center gap-3">
      <Label class="text-sm text-slate-600">Предмет:</Label>
      <Select v-model="selectedSubject">
        <SelectTrigger class="w-56">
          <SelectValue placeholder="Все предметы" />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="all">Все предметы</SelectItem>
          <SelectItem v-for="s in subjects" :key="s.id" :value="String(s.id)">{{ s.name }}</SelectItem>
        </SelectContent>
      </Select>
    </div>

    <section class="grid grid-cols-1 gap-4 lg:grid-cols-2">
      <Card v-for="work in filtered" :key="work.id">
        <CardHeader class="flex flex-row items-start gap-3 space-y-0">
          <div class="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-sky-50 text-sky-900">
            <ClipboardList class="h-5 w-5" />
          </div>
          <div class="min-w-0 flex-1">
            <Badge variant="secondary" class="mb-2">{{ subjectName(work.subject_id) }}</Badge>
            <CardTitle class="text-lg">{{ work.title }}</CardTitle>
            <CardDescription class="mt-2">{{ work.description || 'Описание не добавлено.' }}</CardDescription>
            <p class="mt-3 text-xs text-slate-400">ID работы: {{ work.id }}</p>
          </div>
        </CardHeader>
        <CardContent>
          <Button variant="outline" @click="router.push({ path: '/education/tasks', query: { work: work.id } })">
            Посмотреть задания
          </Button>
        </CardContent>
      </Card>
      <p v-if="loading" class="text-sm text-slate-500">Загрузка...</p>
      <p v-else-if="!loadError && filtered.length === 0" class="text-sm text-slate-500">Работы не найдены.</p>
    </section>

    <Dialog v-model:open="showForm">
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Новая работа</DialogTitle>
          <DialogDescription>Название, предмет и описание.</DialogDescription>
        </DialogHeader>
        <form class="space-y-4" @submit.prevent="createWork">
          <div class="space-y-2">
            <Label for="work-title">Название</Label>
            <Input id="work-title" v-model="title" placeholder="Название работы" />
          </div>
          <div class="space-y-2">
            <Label>Предмет</Label>
            <Select v-model="subjectId">
              <SelectTrigger><SelectValue placeholder="Выберите предмет" /></SelectTrigger>
              <SelectContent>
                <SelectItem v-for="s in subjects" :key="s.id" :value="String(s.id)">{{ s.name }}</SelectItem>
              </SelectContent>
            </Select>
          </div>
          <div class="space-y-2">
            <Label for="work-desc">Описание (необязательно)</Label>
            <Textarea id="work-desc" v-model="description" rows="3" placeholder="Описание работы" />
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