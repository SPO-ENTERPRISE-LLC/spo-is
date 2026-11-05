<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { Plus, ShieldCheck } from 'lucide-vue-next'
import { authApi } from '@/api/auth'
import { ApiError } from '@/api/client'
import type { SessionProviderResponse } from '@/api/types'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import AppAlert from '@/components/AppAlert.vue'

const providers = ref<SessionProviderResponse[]>([])
const showForm = ref(false)
const name = ref('')
const formError = ref('')
const loadError = ref<{ message: string; kind: ApiError['kind']; retryable: boolean } | null>(null)
const loading = ref(false)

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
    providers.value = await authApi.listProviders()
  } catch (e) { setError(e, 'load') } finally { loading.value = false }
}

async function createProvider() {
  formError.value = ''
  try {
    await authApi.createProvider(name.value)
    name.value = ''
    showForm.value = false
    await load()
  } catch (e) { setError(e, 'form') }
}

onMounted(load)
</script>

<template>
  <main class="min-w-0 space-y-6">
    <div class="flex flex-wrap items-start justify-between gap-4">
      <div>
        <p class="text-sm font-medium text-sky-800">Авторизация</p>
        <h1 class="mt-2 text-3xl font-bold text-slate-900">Провайдеры</h1>
        <p class="mt-2 text-sm text-slate-500">Справочник провайдеров авторизации.</p>
      </div>
      <Button @click="showForm = true"><Plus class="mr-2 h-4 w-4" /> Создать провайдера</Button>
    </div>

    <AppAlert
      v-if="loadError"
      :kind="loadError.kind === 'offline' ? 'offline' : 'server'"
      :title="loadError.kind === 'offline' ? 'Проблемы с соединением' : 'Не удалось загрузить данные'"
      :message="loadError.message"
      :retryable="loadError.retryable"
      @retry="load"
    />

    <Card>
      <CardHeader class="flex flex-row items-center justify-between space-y-0">
        <CardTitle>Провайдеры</CardTitle>
        <Badge variant="secondary">Всего: {{ providers.length }}</Badge>
      </CardHeader>
      <CardContent class="p-0">
        <div class="divide-y divide-slate-100">
          <article v-for="p in providers" :key="p.id" class="flex items-center justify-between gap-3 p-4">
            <div class="flex min-w-0 items-center gap-3">
              <div class="rounded-xl bg-sky-50 p-3 text-sky-900"><ShieldCheck class="h-5 w-5" /></div>
              <p class="truncate font-semibold text-slate-900">{{ p.name }}</p>
            </div>
            <Badge variant="secondary">ID {{ p.id }}</Badge>
          </article>
          <p v-if="loading" class="p-8 text-center text-sm text-slate-500">Загрузка...</p>
          <p v-else-if="!loadError && providers.length === 0" class="p-8 text-center text-sm text-slate-500">
            Провайдеров нет.
          </p>
        </div>
      </CardContent>
    </Card>

    <Dialog v-model:open="showForm">
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Новый провайдер</DialogTitle>
          <DialogDescription>Укажите название (латиницей).</DialogDescription>
        </DialogHeader>
        <form class="space-y-4" @submit.prevent="createProvider">
          <div class="space-y-2">
            <Label for="provider-name">Название</Label>
            <Input id="provider-name" v-model="name" maxlength="256" placeholder="Например, corporate" />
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