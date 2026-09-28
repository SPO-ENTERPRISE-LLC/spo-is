#!/usr/bin/env bash

set -u

BASE_URL="${BASE_URL:-http://localhost:8000}"
API="$BASE_URL/api/v1"
SUFFIX="$(date +%s)$RANDOM"

PASS=0
FAIL=0
BODY=""
STATUS=""

if [ -t 1 ]; then G=$'\033[32m'; R=$'\033[31m'; B=$'\033[1m'; N=$'\033[0m'; else G=""; R=""; B=""; N=""; fi

call() {
  local method="$1" url="$2"; shift 2
  local out
  out="$(curl -s -X "$method" -w $'\n%{http_code}' "$url" "$@")" || { BODY=""; STATUS="000"; return; }
  STATUS="${out##*$'\n'}"
  BODY="${out%$'\n'*}"
}

json_id() { printf '%s' "$1" | grep -o '"id":[0-9]*' | head -1 | cut -d: -f2; }

check() { 
  if [ "$STATUS" = "$2" ]; then
    PASS=$((PASS+1)); echo "${G}PASS${N} $1 ($STATUS)"
  else
    FAIL=$((FAIL+1)); echo "${R}FAIL${N} $1: ожидался $2, получен $STATUS"; echo "     $BODY"
  fi
}

contains() { 
  if printf '%s' "$BODY" | grep -q -- "$2"; then
    PASS=$((PASS+1)); echo "${G}PASS${N} $1"
  else
    FAIL=$((FAIL+1)); echo "${R}FAIL${N} $1: в ответе нет '$2'"; echo "     $BODY"
  fi
}

json() { call "$1" "$2" -H 'Content-Type: application/json' -d "$3"; }

call GET "$BASE_URL/health"; check "GET /health" 200

json POST "$API/students/groups/" "{\"name\":\"Group $SUFFIX\"}"; check "POST /students/groups/" 200
GROUP_ID="$(json_id "$BODY")"
call GET "$API/students/groups/"; check "GET /students/groups/" 200

json POST "$API/students/" "{\"group_id\":$GROUP_ID,\"corporate_id\":\"corp-$SUFFIX\",\"name\":\"Ivan\",\"surname\":\"Ivanov\"}"
check "POST /students/" 200
STUDENT_ID="$(json_id "$BODY")"
json POST "$API/students/" "{\"group_id\":$GROUP_ID,\"corporate_id\":\"corp-$SUFFIX\",\"name\":\"Petr\",\"surname\":\"Petrov\"}"
check "POST /students/ дубликат corporate_id" 409
call GET "$API/students/$STUDENT_ID"; check "GET /students/{id}" 200
call GET "$API/students/999999999"; check "GET /students/{id} несуществующий" 404
call GET "$API/students/group/$GROUP_ID"; check "GET /students/group/{group_id}" 200
contains "в группе есть созданный студент" "corp-$SUFFIX"
call GET "$API/students/"; check "GET /students/" 200

json POST "$API/subjects/" "{\"name\":\"Subject $SUFFIX\"}"; check "POST /subjects/" 200
SUBJECT_ID="$(json_id "$BODY")"
call GET "$API/subjects/"; check "GET /subjects/" 200
call GET "$API/subjects/$SUBJECT_ID"; check "GET /subjects/{id}" 200
call GET "$API/subjects/999999999"; check "GET /subjects/{id} несуществующий" 404

json POST "$API/subjects/works/" "{\"subject_id\":$SUBJECT_ID,\"title\":\"Work $SUFFIX\",\"description\":\"desc\"}"
check "POST /subjects/works/" 200
WORK_ID="$(json_id "$BODY")"
call GET "$API/subjects/works/$WORK_ID"; check "GET /subjects/works/{id}" 200
call GET "$API/subjects/works/subject/$SUBJECT_ID"; check "GET /subjects/works/subject/{subject_id}" 200
call GET "$API/subjects/works/999999999"; check "GET /subjects/works/{id} несуществующий" 404

json POST "$API/tasks/" "{\"work_id\":$WORK_ID,\"group_id\":$GROUP_ID,\"starts_at\":\"2030-01-01T09:00:00Z\",\"ends_at\":\"2030-01-02T09:00:00Z\"}"
check "POST /tasks/" 200
TASK_ID="$(json_id "$BODY")"
call GET "$API/tasks/"; check "GET /tasks/" 200
call GET "$API/tasks/$TASK_ID"; check "GET /tasks/{id}" 200
call GET "$API/tasks/999999999"; check "GET /tasks/{id} несуществующий" 404
call GET "$API/tasks/work/$WORK_ID"; check "GET /tasks/work/{work_id}" 200
call GET "$API/tasks/group/$GROUP_ID"; check "GET /tasks/group/{group_id}" 200

TMP="$(mktemp)"; printf 'answer-%s' "$SUFFIX" > "$TMP"
call POST "$API/files/" -F "file=@$TMP;filename=answer-$SUFFIX.txt;type=text/plain"; check "POST /files/ (upload)" 200
FILE_ID="$(json_id "$BODY")"
call POST "$API/files/" -F "file=@$TMP;filename=other-name.txt;type=text/plain"
contains "повторная загрузка того же контента дедуплицируется" "\"id\":$FILE_ID,"
call GET "$API/files/"; check "GET /files/" 200
call GET "$API/files/$FILE_ID"; check "GET /files/{id}" 200
call GET "$API/files/999999999"; check "GET /files/{id} несуществующий" 404
DL="$(mktemp)"
CODE="$(curl -s -o "$DL" -w '%{http_code}' "$API/files/$FILE_ID/download")"
STATUS="$CODE"; BODY=""; check "GET /files/{id}/download" 200
if cmp -s "$TMP" "$DL"; then PASS=$((PASS+1)); echo "${G}PASS${N} скачанный file совпадает с загруженным"
else FAIL=$((FAIL+1)); echo "${R}FAIL${N} скачанный file отличается от загруженного"; fi
rm -f "$TMP" "$DL"

SUB="{\"task_id\":$TASK_ID,\"student_id\":$STUDENT_ID,\"submitted_by_user_id\":1,\"submitted_via\":\"web\",\"file_id\":$FILE_ID}"
json POST "$API/tasks/submissions/" "$SUB"; check "POST /tasks/submissions/" 200
SUBMISSION_ID="$(json_id "$BODY")"
json POST "$API/tasks/submissions/" "$SUB"; check "POST /tasks/submissions/ повторная сдача" 409
call GET "$API/tasks/submissions/"; check "GET /tasks/submissions/" 200
call GET "$API/tasks/submissions/$SUBMISSION_ID"; check "GET /tasks/submissions/{id}" 200
call GET "$API/tasks/submissions/999999999"; check "GET /tasks/submissions/{id} несуществующий" 404
call GET "$API/tasks/submissions/task/$TASK_ID"; check "GET /tasks/submissions/task/{task_id}" 200
call GET "$API/tasks/submissions/student/$STUDENT_ID"; check "GET /tasks/submissions/student/{student_id}" 200

echo
echo "${G}Passed: $PASS${N}, ${R}Failed: $FAIL${N}"
[ "$FAIL" -eq 0 ]
