const USERS_KEY = 'spo-is-users-registry'
const SESSIONS_KEY = 'spo-is-sessions-registry'

export interface SessionRecord {
  id: string
  user_id: string
  provider_id: number
  external_id: string
  created_at: string
  revoked_at: string | null
  login?: string
  corporate_id?: string | null
  provider_name?: string
}

export const registry = {
  getUsers(): string[] {
    try { return JSON.parse(localStorage.getItem(USERS_KEY) ?? '[]') } catch { return [] }
  },
  setUsers(ids: string[]) { localStorage.setItem(USERS_KEY, JSON.stringify(ids)) },
  addUser(id: string) {
    const set = new Set(this.getUsers())
    set.add(id)
    this.setUsers([...set])
  },
  removeUser(id: string) { this.setUsers(this.getUsers().filter(x => x !== id)) },

  getSessions(): SessionRecord[] {
    try { return JSON.parse(localStorage.getItem(SESSIONS_KEY) ?? '[]') } catch { return [] }
  },
  setSessions(list: SessionRecord[]) { localStorage.setItem(SESSIONS_KEY, JSON.stringify(list)) },
  addSession(record: SessionRecord) {
    const list = this.getSessions().filter(r => r.id !== record.id)
    list.push(record)
    this.setSessions(list)
  },
  updateSession(id: string, patch: Partial<SessionRecord>) {
    this.setSessions(this.getSessions().map(r => r.id === id ? { ...r, ...patch } : r))
  },
  clear() {
    localStorage.removeItem(USERS_KEY)
    localStorage.removeItem(SESSIONS_KEY)
  },
}