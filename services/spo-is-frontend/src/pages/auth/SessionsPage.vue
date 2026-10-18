<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { Ban, Monitor, Plus, Search } from 'lucide-vue-next'
import { authApi } from '@/api/auth'
import { ApiError } from '@/api/client'
import type { SessionProviderResponse, AuthSessionLookupResponse } from '@/api/types'
import type { SessionRecord } from '@/api/storage'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import AppAlert from '@/components/AppAlert.vue'

const sessions = ref<SessionRecord[]>([])
const providers = ref<SessionProviderResponse[]>([])

const showForm = ref(false)
const mode = ref<'login' | 'corporate_id'>('login')
const identifier = ref('')
const password = ref('')
const providerName = ref('')
const externalId = ref('')
const formError = ref('')
const actionError = ref('')

const searchProvider = ref('')
const searchExternalId = ref('')
const lookup = ref<AuthSessionLookupResponse | null>(null)
const lookupError = ref('')
const loadError = ref<{ message: string; kind: ApiError['kind']; retryable: boolean } | null>(null)
const loading = ref(false)

function providerNameById(id: number) { return providers.value.find(p => p.id === id)?.name ?? `#${id}` }
function formatDate(v: string) { return new Date(v).toLocaleString('ru-RU') }

function setError(e: unknown, target: 'load' | 'form' | 'action' | 'lookup') {
  if (e instanceof ApiError) {
    if (target === 'load') loadError.value = { message: e.message, kind: e.kind, retryable: e.retryable }
    else if (target === 'form') formError.value = e.message
    else if (target === 'action') actionError.value = e.message
    else lookupError.value = e.message
  } else {
    console.error(e)
    const msg = 'Что-то пошло не так. Попробуйте ещё раз.'
    if (target === 'load') loadError.value = { message: msg, kind: 'unknown', retryable: true }
    else if (target === 'form') formError.value = msg
    else if (target === 'action') actionError.value = msg
    else lookupError.value = msg
  }
}

async function load() {
  loading.value = true
  loadError.value = null
  sessions.value = authApi.listSessions()
  try {
    providers.value = await authApi.listProviders()
    if (!providerName.value && providers.value.length) providerName.value = providers.value[0].name
  } catch (e) { setError(e, 'load') } finally { loading.value = false }
}

async function createSession() {
  formError.value = ''
  try {
    const base = { password: password.value, provider: providerName.value, external_id: externalId.value }
    const payload = mode.value === 'login'
      ? { ...base, login: identifier.value }
      : { ...base, corporate_id: identifier.value }
    await authApi.createSession(payload)
    identifier.value = ''
    password.value = ''
    externalId.value = ''
    showForm.value = false
    sessions.value = authApi.listSessions()
  } catch (e) { setError(e, 'form') }
}

async function revokeSession(id: string) {
  actionError.value = ''
  try {
    await authApi.revokeSession(id)
    sessions.value = authApi.listSessions()
  } catch (e) { setError(e, 'action') }
}

async function runSearch() {
  lookup.value = null
  lookupError.value = ''
  if (!searchProvider.value.trim() || !searchExternalId.value.trim()) return
  try {
    lookup.value = await authApi.getCurrentSession(searchProvider.value.trim(), searchExternalId.value.trim())
  } catch (e) { setError(e, 'lookup') }
}

function resetSearch() {
  searchProvider.value = ''
  searchExternalId.value = ''
  lookup.value = null
  lookupError.value = ''
}

onMounted(load)
</script>

<template>
  <main class="min-w-0 space-y-6">
    <div class="flex flex-wrap items-start justify-between gap-4">
      <div>
        <p class="text-sm font-medium text-sky-800">Авторизация</p>
        <h1 class="mt-2 text-3xl font-bold text-slate-900">Сессии</h1>
        <p class="mt-2 text-sm text-slate-500">Просмотр, создание и отзыв сессий.</p>
      </div>
      <Button @click="showForm = true"><Plus class="mr-2 h-4 w-4" /> Создать сессию</Button>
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

    <section class="grid grid-cols-1 gap-3 sm:grid-cols-[1fr_1fr_auto_auto]">
      <div class="space-y-2">
        <Label for="search-provider" class="text-sm text-slate-600">Провайдер</Label>
        <Input id="search-provider" v-model="searchProvider" placeholder="Например, local" />
      </div>
      <div class="space-y-2">
        <Label for="search-ext" class="text-sm text-slate-600">external_id</Label>
        <Input id="search-ext" v-model="searchExternalId" placeholder="Внешний идентификатор" />
      </div>
      <Button class="self-end" @click="runSearch"><Search class="mr-1.5 h-4 w-4" /> Найти</Button>
      <Button variant="outline" class="self-end" @click="resetSearch">Сбросить</Button>
    </section>

    <div v-if="lookup" class="rounded-xl border border-emerald-200 bg-emerald-50 p-3 text-sm text-emerald-800">
      <p class="font-semibold">Найдено</p>
      <p class="mt-1 text-xs">user_id: {{ lookup.user_id }}</p>
      <p class="text-xs">session_id: {{ lookup.session_id }}</p>
      <p v-if="lookup.corporate_id" class="text-xs">corporate_id: {{ lookup.corporate_id }}</p>
    </div>
    <AppAlert v-if="lookupError" kind="not_found" :message="lookupError" />

    <Card>
      <CardHeader class="flex flex-row items-center justify-between space-y-0">
        <CardTitle>Сессии</CardTitle>
        <Badge variant="secondary">Записей: {{ sessions.length }}</Badge>
      </CardHeader>
      <CardContent class="p-0">
        <div class="divide-y divide-slate-100">
          <article v-for="s in sessions" :key="s.id" class="flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
            <div class="flex min-w-0 items-start gap-3">
              <div class="rounded-xl bg-sky-50 p-3 text-sky-900"><Monitor class="h-5 w-5" /></div>
              <div class="min-w-0">
                <p class="font-semibold text-slate-900">{{ s.login || s.corporate_id || s.user_id }}</p>
                <p class="mt-1 text-xs text-slate-500">
                  Провайдер: {{ s.provider_name || providerNameById(s.provider_id) }} · external_id: {{ s.external_id }}
                </p>
                <p class="mt-1 text-xs text-slate-400">Создана: {{ formatDate(s.created_at) }}</p>
                <p v-if="s.revoked_at" class="mt-1 text-xs text-slate-400">Отозвана: {{ formatDate(s.revoked_at) }}</p>
              </div>
            </div>
            <div class="flex items-center gap-2 self-start sm:self-center">
              <Badge :variant="s.revoked_at ? 'secondary' : 'default'">
                {{ s.revoked_at ? 'Отозвана' : 'Активна' }}
              </Badge>
              <Button v-if="!s.revoked_at" variant="outline" size="sm" @click="revokeSession(s.id)">
                <Ban class="mr-1.5 h-3.5 w-3.5" /> Отозвать
              </Button>
            </div>
          </article>
          <p v-if="loading" class="p-8 text-center text-sm text-slate-500">Загрузка...</p>
          <p v-else-if="!loadError && sessions.length === 0" class="p-8 text-center text-sm text-slate-500">
            Созданных сессий нет. Они появятся здесь после создания через форму или через создание студента.
          </p>
        </div>
      </CardContent>
    </Card>

    <Dialog v-model:open="showForm">
      <DialogContent class="sm:max-w-xl">
        <DialogHeader>
          <DialogTitle>Новая сессия</DialogTitle>
          <DialogDescription>Вход по логину или corporate_id.</DialogDescription>
        </DialogHeader>
        <form class="space-y-4" @submit.prevent="createSession">
          <div class="inline-flex rounded-xl border border-slate-200 p-1">
            <Button
              type="button"
              size="sm"
              :variant="mode === 'login' ? 'default' : 'ghost'"
              @click="mode = 'login'"
            >
              По логину
            </Button>
            <Button
              type="button"
              size="sm"
              :variant="mode === 'corporate_id' ? 'default' : 'ghost'"
              @click="mode = 'corporate_id'"
            >
              По corporate_id
            </Button>
          </div>

          <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div class="space-y-2">
              <Label for="identifier">{{ mode === 'login' ? 'Логин' : 'Corporate ID' }}</Label>
              <Input
                id="identifier"
                v-model="identifier"
                :placeholder="mode === 'login' ? 'st-001' : 'ST-001'"
              />
            </div>
            <div class="space-y-2">
              <Label for="password">Пароль</Label>
              <Input id="password" v-model="password" type="password" placeholder="Пароль" />
            </div>
            <div class="space-y-2">
              <Label>Провайдер</Label>
              <Select v-model="providerName">
                <SelectTrigger><SelectValue placeholder="Выберите провайдера" /></SelectTrigger>
                <SelectContent>
                  <SelectItem v-for="p in providers" :key="p.id" :value="p.name">{{ p.name }}</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div class="space-y-2">
              <Label for="external-id">external_id</Label>
              <Input id="external-id" v-model="externalId" placeholder="Внешний идентификатор" />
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