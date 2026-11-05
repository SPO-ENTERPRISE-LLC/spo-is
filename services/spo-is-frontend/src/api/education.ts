import { http } from './client'
import type { StudentGroup, Student, Subject, Work, Task, FileMeta, Submission } from './types'

export const educationApi = {
  listGroups: () => http.get<StudentGroup[]>('/students/groups/').then(r => r.data),
  createGroup: (name: string) => http.post<StudentGroup>('/students/groups/', { name }).then(r => r.data),

  listStudents: () => http.get<Student[]>('/students/').then(r => r.data),
  getStudent: (id: number) => http.get<Student>(`/students/${id}`).then(r => r.data),
  listStudentsByGroup: (gid: number) => http.get<Student[]>(`/students/group/${gid}`).then(r => r.data),
  createStudent: (data: Omit<Student, 'id'>) => http.post<Student>('/students/', data).then(r => r.data),

  listSubjects: () => http.get<Subject[]>('/subjects/').then(r => r.data),
  getSubject: (id: number) => http.get<Subject>(`/subjects/${id}`).then(r => r.data),
  createSubject: (name: string) => http.post<Subject>('/subjects/', { name }).then(r => r.data),

  listWorksBySubject: (sid: number) => http.get<Work[]>(`/subjects/works/subject/${sid}`).then(r => r.data),
  createWork: (data: Omit<Work, 'id'>) => http.post<Work>('/subjects/works/', data).then(r => r.data),
  listWorks: async () => {
    const subjects = await http.get<Subject[]>('/subjects/').then(r => r.data)
    const lists = await Promise.all(subjects.map(s => http.get<Work[]>(`/subjects/works/subject/${s.id}`).then(r => r.data)))
    return lists.flat()
  },

  listTasks: () => http.get<Task[]>('/tasks/').then(r => r.data),
  getTask: (id: number) => http.get<Task>(`/tasks/${id}`).then(r => r.data),
  listTasksByGroup: (gid: number) => http.get<Task[]>(`/tasks/group/${gid}`).then(r => r.data),
  listTasksByWork: (wid: number) => http.get<Task[]>(`/tasks/work/${wid}`).then(r => r.data),
  createTask: (data: { work_id: number; group_id: number; starts_at: string | null; ends_at: string | null }) =>
    http.post<Task>('/tasks/', data).then(r => r.data),

  listSubmissions: () => http.get<Submission[]>('/tasks/submissions/').then(r => r.data),
  getSubmission: (id: number) => http.get<Submission>(`/tasks/submissions/${id}`).then(r => r.data),
  listSubmissionsByTask: (tid: number) => http.get<Submission[]>(`/tasks/submissions/task/${tid}`).then(r => r.data),
  listSubmissionsByStudent: (sid: number) => http.get<Submission[]>(`/tasks/submissions/student/${sid}`).then(r => r.data),
  createSubmission: (data: { task_id: number; student_id: number; submitted_by_user_id: number; submitted_via: string; file_id: number }) =>
    http.post<Submission>('/tasks/submissions/', data).then(r => r.data),

  listFiles: () => http.get<FileMeta[]>('/files/').then(r => r.data),
  getFileMeta: (id: number) => http.get<FileMeta>(`/files/${id}`).then(r => r.data),
  downloadFile: (id: number) => http.get<Blob>(`/files/${id}/download`, { responseType: 'blob' }).then(r => r.data),
  uploadFile: (file: File) => {
    const fd = new FormData()
    fd.append('file', file)
    return http.post<FileMeta>('/files/', fd).then(r => r.data)
  },
}