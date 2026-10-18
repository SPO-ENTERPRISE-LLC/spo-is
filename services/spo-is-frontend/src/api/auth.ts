import { http } from './client'
import { registry, type SessionRecord } from './storage'
import type { UserResponse, SessionProviderResponse, UserSessionResponse, AuthSessionLookupResponse } from './types'

export const authApi = {
  async createUser(data: { login: string; password: string; corporate_id?: string | null }): Promise<UserResponse> {
    const user = (await http.post<UserResponse>('/users', data)).data
    registry.addUser(user.id)
    return user
  },
  getUser: (id: string) => http.get<UserResponse>(`/users/${id}`).then(r => r.data),
  async deactivateUser(id: string): Promise<void> {
    await http.delete(`/users/${id}`)
    registry.removeUser(id)
  },
  async listUsers(): Promise<UserResponse[]> {
    const ids = registry.getUsers()
    const results = await Promise.allSettled(ids.map(id => http.get<UserResponse>(`/users/${id}`).then(r => r.data)))
    const users: UserResponse[] = []
    results.forEach((res, i) => {
      if (res.status === 'fulfilled') users.push(res.value)
      else registry.removeUser(ids[i])
    })
    return users
  },

  listProviders: () => http.get<SessionProviderResponse[]>('/auth/providers').then(r => r.data),
  createProvider: (name: string) => http.post<SessionProviderResponse>('/auth/providers', { name }).then(r => r.data),

  async createSession(
    data: { password: string; provider: string; external_id: string } & ({ login: string } | { corporate_id: string }),
  ): Promise<UserSessionResponse> {
    const session = (await http.post<UserSessionResponse>('/auth/sessions', data)).data
    const record: SessionRecord = {
      ...session,
      login: 'login' in data ? data.login : undefined,
      corporate_id: 'corporate_id' in data ? data.corporate_id : undefined,
      provider_name: data.provider,
    }
    registry.addSession(record)
    return session
  },
  getCurrentSession: (provider: string, external_id: string) =>
    http.get<AuthSessionLookupResponse>('/auth/sessions/current', { params: { provider, external_id } }).then(r => r.data),
  async revokeSession(id: string): Promise<void> {
    await http.delete(`/auth/sessions/${id}`)
    registry.updateSession(id, { revoked_at: new Date().toISOString() })
  },
  listSessions: () => registry.getSessions(),
}