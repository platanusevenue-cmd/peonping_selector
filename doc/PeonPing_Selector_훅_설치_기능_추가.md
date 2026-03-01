│ Plan to implement                                                                                                    │
│                                                                                                                      │
│ Plan: PeonPing Selector — 훅 설치 기능 추가                                                                          │
│                                                                                                                      │
│ Context                                                                                                              │
│                                                                                                                      │
│ 현재 Selector 앱은 보이스팩 다운로드/관리만 하고, Claude Code가 실제로 소리를 트리거하는                             │
│ 훅 스크립트와 settings.json 등록은 전혀 수행하지 않는다.                                                             │
│ 따라서 팩을 설치·활성화해도 소리가 전혀 나지 않는 상태.                                                              │
│                                                                                                                      │
│ 추가할 것                                                                                                            │
│                                                                                                                      │
│ 1. peon_hook.js (새 파일 — Selector가 자동 생성)                                                                     │
│                                                                                                                      │
│ - 언어: Node.js (Claude Code 실행에 Node.js 필수 → 항상 사용 가능)                                                   │
│ - 위치: ~/.claude/hooks/peon-ping/peon_hook.js                                                                       │
│ - 역할: Claude Code 훅 이벤트(stdin JSON) → CESP 카테고리 매핑 → 사운드 파일 선택 → 비동기 재생                      │
│                                                                                                                      │
│ 이벤트 매핑:                                                                                                         │
│                                                                                                                      │
│ ┌──────────────────────────────────┬──────────────────┐                                                              │
│ │        Claude Code Event         │  CESP Category   │                                                              │
│ ├──────────────────────────────────┼──────────────────┤                                                              │
│ │ SessionStart                     │ session.start    │                                                              │
│ ├──────────────────────────────────┼──────────────────┤                                                              │
│ │ UserPromptSubmit                 │ task.acknowledge │                                                              │
│ ├──────────────────────────────────┼──────────────────┤                                                              │
│ │ Stop                             │ task.complete    │                                                              │
│ ├──────────────────────────────────┼──────────────────┤                                                              │
│ │ PostToolUseFailure               │ task.error       │                                                              │
│ ├──────────────────────────────────┼──────────────────┤                                                              │
│ │ Notification (permission_prompt) │ input.required   │                                                              │
│ ├──────────────────────────────────┼──────────────────┤                                                              │
│ │ Notification (idle_prompt)       │ user.spam        │                                                              │
│ └──────────────────────────────────┴──────────────────┘                                                              │
│                                                                                                                      │
│ 오디오 재생 방식 (비동기, 논블로킹):                                                                                 │
│ - 런타임에 임시 .ps1 파일 생성                                                                                       │
│ - 내용: Add-Type + WinMM.dll mciSendStringW → MCI open/play wait/close + 자기 삭제                                   │
│ - child_process.spawn(..., { detached: true, stdio: 'ignore' }) + .unref() 로 즉시 반환                              │
│ - hook 스크립트 자체는 즉시 exit 0                                                                                   │
│                                                                                                                      │
│ 2. ~/.claude/settings.json 훅 등록                                                                                   │
│                                                                                                                      │
│ 등록할 이벤트: SessionStart, UserPromptSubmit, Stop, PostToolUseFailure, Notification                                │
│                                                                                                                      │
│ {                                                                                                                    │
│   "hooks": {                                                                                                         │
│     "SessionStart": [{"matcher": "", "hooks": [{"type": "command", "command": "node                                  │
│ \"C:/path/to/peon_hook.js\""}]}],                                                                                    │
│     ...같은 패턴으로 5개 이벤트 전부...                                                                              │
│   }                                                                                                                  │
│ }                                                                                                                    │
│                                                                                                                      │
│ - 기존 settings.json 내용은 유지 (merge, 덮어쓰지 않음)                                                              │
│ - 중복 등록 방지 (이미 peon_hook.js 포함된 항목 건너뜀)                                                              │
│                                                                                                                      │
│ 3. peonping_selector.py / peonping_selector_en.py 변경                                                               │
│                                                                                                                      │
│ 새 상수 (파일 상단):                                                                                                 │
│                                                                                                                      │
│ SETTINGS_FILE = Path.home() / ".claude" / "settings.json"                                                            │
│ HOOK_SCRIPT   = PEON_DIR / "peon_hook.js"                                                                            │
│ HOOK_EVENTS   = ["SessionStart", "UserPromptSubmit", "Stop", "PostToolUseFailure", "Notification"]                   │
│ HOOK_JS_CONTENT = """...(peon_hook.js 소스코드 문자열)..."""                                                         │
│                                                                                                                      │
│ 새 함수 (핵심 로직):                                                                                                 │
│                                                                                                                      │
│ - check_hook_installed() -> bool — settings.json에 peon_hook.js 포함 훅 존재 여부                                    │
│ - install_hooks() -> tuple[bool, str] — HOOK_JS_CONTENT 파일 작성 + settings.json 머지                               │
│ - uninstall_hooks() -> tuple[bool, str] — settings.json에서 peon_hook.js 관련 항목 제거                              │
│                                                                                                                      │
│ UI 변경 (_build_header):                                                                                             │
│                                                                                                                      │
│ 헤더 우측에 훅 상태 버튼 추가:                                                                                       │
│ - 미설치 시: ⚡ 훅 설치 (accent 색, 클릭 → 설치)                                                                     │
│ - 설치됨 시: ✓ 훅 설치됨 (green 색, 클릭 → 제거 확인 다이얼로그)                                                     │
│                                                                                                                      │
│ _sync_local() 변경:                                                                                                  │
│                                                                                                                      │
│ - self.hook_installed = check_hook_installed() 추가                                                                  │
│ - _refresh_hook_btn() 호출                                                                                           │
│                                                                                                                      │
│ 새 메서드:                                                                                                           │
│                                                                                                                      │
│ - _refresh_hook_btn() — 버튼 텍스트/색상 갱신                                                                        │
│ - _do_install_hooks() — install_hooks() 호출, 성공 시 _sync_local() + 상태 갱신                                      │
│ - _do_uninstall_hooks() — 확인 다이얼로그 후 uninstall_hooks() 호출                                                  │
│                                                                                                                      │
│ 수정 파일                                                                                                            │
│                                                                                                                      │
│ - D:\00_DEV\00_PROJECT\15_PeonPing_Selector\peonping_selector.py (KOR)                                               │
│ - D:\00_DEV\00_PROJECT\15_PeonPing_Selector\peonping_selector_en.py (ENG)                                            │
│ - peon_hook.js — Selector가 런타임에 생성 (소스코드로는 별도 관리 불필요)                                            │
│                                                                                                                      │
│ 검증 방법                                                                                                            │
│                                                                                                                      │
│ 1. Selector 실행 → 헤더에 "⚡ 훅 설치" 버튼 표시 확인                                                                │
│ 2. 클릭 → ~/.claude/hooks/peon-ping/peon_hook.js 생성 확인                                                           │
│ 3. ~/.claude/settings.json → 5개 이벤트 훅 등록 확인                                                                 │
│ 4. Claude Code 재시작 후 메시지 전송 → 소리 재생 확인                                                                │
│ 5. 다시 Selector → "✓ 훅 설치됨" 표시, 클릭 → 제거 다이얼로그 → 제거 후 settings.json 정리 확인                      