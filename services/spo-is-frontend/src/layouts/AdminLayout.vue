<script setup lang="ts">
import { ref, watch } from 'vue'
import { RouterLink, RouterView, useRoute } from 'vue-router'
import { logoSvg } from '@/assets/logo'

import {
  LayoutDashboard,
  GraduationCap,
  Users,
  ShieldCheck,
  Monitor,
  BookOpen,
  ClipboardList,
  ListChecks,
  FileCheck,
  Folder,
  Menu,
} from 'lucide-vue-next'

const route = useRoute()
const sidebarOpen = ref(false)

watch(() => route.fullPath, () => {
  sidebarOpen.value = false
})

const navigation = [
  {
    title: 'Обзор',
    items: [
      { label: 'Главная', to: '/', icon: LayoutDashboard },
    ],
  },
  {
    title: 'Образование',
    items: [
      { label: 'Группы', to: '/education/groups', icon: GraduationCap },
      { label: 'Студенты', to: '/education/students', icon: Users },
      { label: 'Предметы', to: '/education/subjects', icon: BookOpen },
      { label: 'Работы', to: '/education/works', icon: ClipboardList },
      { label: 'Задания', to: '/education/tasks', icon: ListChecks },
      { label: 'Сдачи заданий', to: '/education/submissions', icon: FileCheck },
      { label: 'Файлы', to: '/education/files', icon: Folder },
    ],
  },
  {
    title: 'Авторизация',
    items: [
      { label: 'Пользователи', to: '/auth/users', icon: Users },
      { label: 'Провайдеры', to: '/auth/providers', icon: ShieldCheck },
      { label: 'Сессии', to: '/auth/sessions', icon: Monitor },
    ],
  },
]
</script>

<template>
  <div class="min-h-screen bg-slate-50 text-slate-900">
    <div
      v-if="sidebarOpen"
      class="fixed inset-0 z-40 bg-slate-900/50 backdrop-blur-sm lg:hidden"
      @click="sidebarOpen = false"
    />

    <aside
      class="fixed inset-y-0 left-0 z-50 flex w-72 flex-col bg-sky-900 text-white transition-transform duration-300 lg:w-64 lg:translate-x-0"
      :class="sidebarOpen ? 'translate-x-0' : '-translate-x-full'"
    >
      <div class="flex h-20 shrink-0 items-center gap-3 border-b border-white/10 px-5">
        <div class="flex h-10 w-10 shrink-0 items-center justify-center">
          <span v-html="logoSvg" class="inline-flex" />
        </div>

        <div class="min-w-0">
          <div class="text-base font-bold tracking-tight text-white">SPO-IS</div>
          <div class="mt-0.5 text-xs text-sky-200/80">Панель управления</div>
        </div>
      </div>

      <nav class="flex-1 space-y-6 overflow-y-auto px-3 py-6">
        <section v-for="section in navigation" :key="section.title">
          <h2 class="mb-2 px-3 text-[11px] font-semibold uppercase tracking-[0.12em] text-sky-300/90">
            {{ section.title }}
          </h2>

          <div class="flex flex-col gap-0.5">
            <RouterLink
              v-for="item in section.items"
              :key="item.to"
              :to="item.to"
              exact-active-class="!bg-white !text-sky-950 shadow-sm"
              class="flex min-h-10 items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium text-sky-100 transition-colors hover:bg-white/10 hover:text-white"
            >
              <component :is="item.icon" :size="18" :stroke-width="1.8" class="shrink-0" />
              <span class="min-w-0 flex-1 leading-5">{{ item.label }}</span>
            </RouterLink>
          </div>
        </section>
      </nav>

      <div class="shrink-0 border-t border-white/10 px-5 py-4">
        <div class="text-sm font-medium text-white">SPO-IS Admin</div>
        <div class="mt-0.5 text-xs text-sky-200/80">Система управления</div>
      </div>
    </aside>

    <div class="flex min-h-screen flex-col lg:pl-64">
      <header class="sticky top-0 z-30 flex h-16 shrink-0 items-center gap-3 border-b border-slate-200 bg-white/90 px-4 backdrop-blur lg:h-20 lg:px-8">
        <button
          class="inline-flex h-10 w-10 shrink-0 items-center justify-center rounded-lg text-slate-600 hover:bg-slate-100 lg:hidden"
          aria-label="Открыть меню"
          @click="sidebarOpen = true"
        >
          <Menu :size="22" />
        </button>

        <div class="min-w-0 flex-1">
          <div class="hidden items-center gap-2 text-xs text-slate-500 sm:flex">
            <span>SPO-IS</span>
            <span class="text-slate-300">/</span>
            <span>Администрирование</span>
          </div>
          <p class="truncate text-sm font-semibold text-slate-800 lg:text-base">
            Управление системой
          </p>
        </div>
      </header>

      <main class="flex-1 p-4 sm:p-6 lg:p-8">
        <RouterView />
      </main>
    </div>
  </div>
</template>