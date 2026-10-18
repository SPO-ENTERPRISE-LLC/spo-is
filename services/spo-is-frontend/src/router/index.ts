import { createRouter, createWebHistory } from 'vue-router'
import AdminLayout from '@/layouts/AdminLayout.vue'
import DashboardPage from '@/pages/DashboardPage.vue'
import GroupsPage from '@/pages/education/GroupsPage.vue'
import StudentsPage from '@/pages/education/StudentsPage.vue'
import SubjectsPage from '@/pages/education/SubjectsPage.vue'
import WorksPage from '@/pages/education/WorksPage.vue'
import TasksPage from '@/pages/education/TasksPage.vue'
import SubmissionsPage from '@/pages/education/SubmissionsPage.vue'
import FilesPage from '@/pages/education/FilesPage.vue'
import UsersPage from '@/pages/auth/UsersPage.vue'
import ProvidersPage from '@/pages/auth/ProvidersPage.vue'
import SessionsPage from '@/pages/auth/SessionsPage.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      component: AdminLayout,
      children: [
        { path: '', name: 'dashboard', component: DashboardPage },
        { path: 'education/groups', name: 'groups', component: GroupsPage },
        { path: 'education/students', name: 'students', component: StudentsPage },
        { path: 'education/subjects', name: 'subjects', component: SubjectsPage },
        { path: 'education/works', name: 'works', component: WorksPage },
        { path: 'education/tasks', name: 'tasks', component: TasksPage },
        { path: 'education/submissions', name: 'submissions', component: SubmissionsPage },
        { path: 'education/files', name: 'files', component: FilesPage },
        { path: 'auth/users', name: 'users', component: UsersPage },
        { path: 'auth/providers', name: 'providers', component: ProvidersPage },
        { path: 'auth/sessions', name: 'sessions', component: SessionsPage },
      ],
    },
  ],
})

export default router