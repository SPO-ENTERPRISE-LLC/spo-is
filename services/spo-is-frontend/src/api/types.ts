export interface StudentGroup { id: number; name: string }
export interface Student { id: number; group_id: number; corporate_id: string; name: string; surname: string; last_name: string | null }
export interface Subject { id: number; name: string }
export interface Work { id: number; subject_id: number; title: string; description: string | null; file_id: number | null }
export interface Task { id: number; work_id: number; group_id: number; created_at: string; starts_at: string | null; ends_at: string | null }
export interface FileMeta { id: number; created_at: string; name: string; mime_type: string; size_bytes: number; sha256: string }
export interface Submission { id: number; task_id: number; student_id: number; submitted_by_user_id: number; submitted_via: string; file_id: number; created_at: string }

export interface UserResponse { id: string; corporate_id: string | null; login: string; is_active: boolean; created_at: string; updated_at: string }
export interface SessionProviderResponse { id: number; name: string }
export interface UserSessionResponse { id: string; user_id: string; provider_id: number; external_id: string; created_at: string; revoked_at: string | null }
export interface AuthSessionLookupResponse { user_id: string; session_id: string; corporate_id: string | null }