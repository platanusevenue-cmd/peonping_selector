# Development Log — PeonPing Voice Pack Selector

Claude Code와 함께 진행한 개발 기록입니다.

---

## 2026-02-28

---

### 1. 기획 및 요구사항 정의

**목표**
- PeonPing 보이스팩을 GUI로 탐색·설치·전환하는 단독형 툴 제작
- 서버 레지스트리 기반으로 신규 팩 자동 감지
- Python 설치 없이 배포 가능한 exe 형태

**조사한 내용**
- PeonPing 레지스트리 URL: `https://peonping.github.io/registry/index.json`
- 팩 설치 경로: `~/.claude/hooks/peon-ping/packs/{name}/`
- 활성 팩 설정: `~/.claude/hooks/peon-ping/config.json` (`active_pack` 키)
- 팩 매니페스트: `openpeon.json` (categories → sounds[] → {file, label, sha256})
- 사운드 다운로드 URL: `https://raw.githubusercontent.com/{source_repo}/{source_ref}/{source_path}/{file}`
- 사운드 포맷: WAV / MP3 / OGG 혼용

---

### 2. v1 — 초기 GUI 구현

**구현 내용**
- tkinter 기반 다크 테마 2패널 레이아웃
- 레지스트리 로드 (30분 캐시)
- 설치 / 활성화 / 삭제 / 미리듣기 기본 기능

**발생한 문제**
| 문제 | 원인 | 해결 |
|------|------|------|
| 한글 볼드체 너무 두꺼움 | `Segoe UI + bold` 조합 | Malgun Gothic (볼드 없음)으로 변경 |
| 미리듣기 작동 안 함 | `winsound`는 WAV만 지원 | Windows MCI (`mciSendStringW`) 추가 — MP3/OGG 지원 |

---

### 3. v2 — 기능 추가

**추가 기능**
- 팩 목록에 사운드 파일 개수 표시 (팩 클릭 없이도 확인)
- 상세 화면에서 카테고리별 개별 사운드 재생 버튼 (▶)
- [peonping.com](https://www.peonping.com) UI 스타일 참고하여 디자인 개선

---

### 4. v3 — 성능 개선 및 버그 수정

#### 4-1. 리스트 스크롤 렉 문제

- **원인**: 팩 130개 × (Frame + Label) = 800개 이상의 위젯 생성 → 드래그 시 렉
- **해결**: 커스텀 위젯 행 → 네이티브 `tk.Listbox`로 교체

#### 4-2. 사운드 개수 열 정렬 불균형

- **원인**: 가변 폰트에서 문자열 패딩으로 우측 정렬 시도 → 들쑥날쑥
- **해결**: Listbox를 두 개(이름 + 개수)로 분리, 공유 스크롤바로 동기화

#### 4-3. 상세 패널 마우스 휠 미작동

- **원인**: 하위 위젯이 이벤트 소비, Canvas까지 전달 안 됨
- **해결**: `bind_all("<MouseWheel>")` 전역 핸들러 — 위젯 트리 탐색 후 가장 가까운 Canvas에 스크롤 전달

#### 4-4. 특정 팩 설치 시 404 오류

- **원인**: 레지스트리의 `source_ref`가 `v1.0.2`인데 실제 태그는 `1.0.2`, 브랜치도 `master`인 경우 있음
- **해결**: `_ref_candidates()` 함수 — 순서대로 폴백 시도
  ```
  v1.0.2 → 1.0.2 → main → master
  ```

#### 4-5. 일부 팩만 목록에 로드되는 버그

- **원인**: `listbox.itemconfig(justify="right")` — `justify`는 `itemconfig`에서 지원하지 않는 옵션 → 첫 번째 팩 이후 루프 중단
- **해결**: `justify` 옵션 제거

#### 4-6. 이름/개수 열 행 높이 불일치

- **원인**: 두 Listbox의 폰트가 달랐음 (Malgun Gothic vs Consolas)
- **해결**: 두 Listbox 모두 `F_UI = ("Malgun Gothic", 10)` 통일

#### 4-7. 기타 코드 리뷰 수정 사항

| 항목 | 문제 | 해결 |
|------|------|------|
| 프로그레스 바 위치 | `winfo_children()[-2]` 인덱스 의존 → 취약 | `_show_progress()` 패턴으로 고정 위치 유지 |
| 버튼 이벤트 누적 | `unbind/rebind` 반복 → 람다 누적 | `_active` 플래그 방식으로 교체 |
| `event.delta` 누락 | 비-Windows 환경 대비 없음 | `hasattr(event, "delta")` 가드 추가 |
| `V.TScrollbar` 스타일 오류 | 커스텀 이름 인식 안 됨 | 내장 이름 `"Vertical.TScrollbar"` 사용 |

---

### 5. 패키징 — PyInstaller 단독 exe

```bash
pyinstaller --onefile --windowed --name "PeonPing_Selector" peonping_selector.py
```

- 빌드 결과: `dist/PeonPing_Selector.exe` (약 11MB)
- 추가 의존성 없음 — 타 PC에서 바로 실행 가능

---

### 6. 아이콘 적용

**목표**: exe 파일 아이콘 + 실행 시 창/태스크바 아이콘 모두 `favicon.ico` 적용

**문제 — 탐색기 줌 레벨별 아이콘 불일치**
- 원인: 원본 `favicon.ico`에 `40×40`, `96×96` 사이즈 누락
- Windows 탐색기가 해당 줌 레벨에서 폴백 아이콘 표시

**해결**
- ICO 헤더를 직접 파싱하여 누락 사이즈 추가
- 최종 포함 사이즈: `16, 20, 24, 32, 40, 48, 64, 96, 128, 256`
- `ie4uinit.exe -ClearIconCache` 로 탐색기 캐시 초기화

**코드 — 런타임 아이콘 적용 (frozen exe 대응)**
```python
try:
    _base = Path(sys._MEIPASS) if getattr(sys, "frozen", False) else Path(__file__).parent
    _ico = _base / "favicon.ico"
    if _ico.exists():
        self.iconbitmap(str(_ico))
except Exception:
    pass
```

**빌드 명령 (ico 번들 포함)**
```bash
pyinstaller --onefile --windowed --name "PeonPing_Selector" \
  --icon="favicon.ico" --add-data="favicon.ico;." --clean peonping_selector.py
```

---

### 7. 한국어 / 영어 버전 분리 빌드

| 파일 | 언어 | 폰트 |
|------|------|------|
| `peonping_selector.py` | 한국어 | Malgun Gothic |
| `peonping_selector_en.py` | English | Segoe UI |

**번역 항목**: UI 레이블, 버튼, 상태바, 메시지박스, 카테고리명, 개수 표기 (`개` → `snd`)

**빌드**
```bash
# 한국어
pyinstaller --onefile --windowed --name "PeonPing_Selector_KOR" \
  --icon="favicon.ico" --add-data="favicon.ico;." peonping_selector.py

# English
pyinstaller --onefile --windowed --name "PeonPing_Selector_ENG" \
  --icon="favicon.ico" --add-data="favicon.ico;." peonping_selector_en.py
```

- 결과물: `dist/PeonPing_Selector_KOR.exe`, `dist/PeonPing_Selector_ENG.exe` (각 약 11MB)

---

### 8. GitHub 배포

- 저장소: **https://github.com/platanusevenue-cmd/peonping_selector**
- README.md: 영문/한글 병기, 원제작자([PeonPing](https://github.com/PeonPing)) 크레딧 및 감사 표기
- 포함 파일: 소스 2종 + 빌드 exe 2종 + 아이콘 + 빌드 스크립트

---

---

## 2026-03-01

---

### 9. v4 — 훅 자동 설치 기능 추가

#### 9-1. 배경 및 문제

기존 Selector는 보이스팩 다운로드·관리만 담당했고, Claude Code가 실제로 소리를 트리거하는
훅 스크립트(`peon_hook.js`)와 `settings.json` 등록은 전혀 수행하지 않았다.
따라서 팩을 설치·활성화해도 소리가 전혀 나지 않는 상태였다.

#### 9-2. 추가한 상수

```python
SETTINGS_FILE = Path.home() / ".claude" / "settings.json"
HOOK_SCRIPT   = PEON_DIR / "peon_hook.js"
HOOK_EVENTS   = ["SessionStart", "UserPromptSubmit", "Stop", "PostToolUseFailure", "Notification"]
HOOK_JS_CONTENT = r"""...(Node.js 훅 스크립트 전문)..."""
```

#### 9-3. peon_hook.js 동작 방식

Claude Code 훅 이벤트 → stdin JSON 파싱 → 카테고리 결정 → 임시 `.ps1` 파일 생성 →
`powershell.exe` 백그라운드 스폰 (`detached + unref`) → `Add-Type` + WinMM MCI로 재생 → 즉시 exit 0

이벤트 매핑:

| Claude Code 이벤트 | CESP 카테고리 |
|---|---|
| `SessionStart` | `session.start` |
| `UserPromptSubmit` | `task.acknowledge` |
| `Stop` | `task.complete` |
| `PostToolUseFailure` | `task.error` |
| `Notification` (permission_prompt) | `input.required` |
| `Notification` (idle_prompt) | `user.spam` |

#### 9-4. 추가한 함수

| 함수 | 역할 |
|------|------|
| `check_hook_installed() -> bool` | 파일 존재 + settings.json 등록 여부 동시 확인 |
| `install_hooks() -> tuple[bool, str]` | JS 파일 작성 + 5개 이벤트 훅 머지 등록 (중복 방지) |
| `uninstall_hooks() -> tuple[bool, str]` | settings.json 항목 제거 + 파일 삭제 |

#### 9-5. UI 변경 — 헤더 훅 상태 버튼

헤더 우측에 토글 버튼 추가:

- 미설치: `⚡ 훅 설치` (accent 보라 배경)
- 설치됨: `✓ 훅 설치됨` (어두운 배경 + 초록 글자)
- 클릭 시: 설치/제거 토글. 제거 시 확인 다이얼로그 표시.

관련 메서드:

```python
_refresh_hook_btn()    # 버튼 텍스트/색상 갱신
_hook_btn_click()      # 상태에 따라 install/uninstall 분기
_do_install_hooks()    # install_hooks() 호출 → _sync_local()
_do_uninstall_hooks()  # 확인 다이얼로그 → uninstall_hooks() → _sync_local()
```

#### 9-6. 첫 실행 자동 설치

`_initial_load()`에서 훅 미설치 시 자동 실행:

```python
def _initial_load(self):
    self._sync_local()
    if not self.hook_installed:       # 첫 실행(훅 미설치) 감지
        ok, _ = install_hooks()
        if ok:
            self._sync_local()        # 버튼 상태 즉시 갱신
    self._set_status("레지스트리 로딩 중...")
    threading.Thread(target=self._fetch_reg, ...).start()
```

사용자 흐름:
```
exe 더블클릭
  → 훅 자동 설치 (peon_hook.js + settings.json)
  → 팩 설치 & 활성화
  → Claude Code 재시작
  → 소리 재생 ✓
```

#### 9-7. exe 재빌드

```bash
python -m PyInstaller PeonPing_Selector_KOR.spec
python -m PyInstaller PeonPing_Selector_ENG.spec
```

- 빌드 도구: PyInstaller 6.19.0 / Python 3.12.8
- 결과물: `dist/PeonPing_Selector_KOR.exe`, `dist/PeonPing_Selector_ENG.exe` (각 약 11.4MB)

---

## 최종 파일 구성

```
peonping_selector/
├── peonping_selector.py          # 소스 (한국어)
├── peonping_selector_en.py       # 소스 (English)
├── favicon.ico                   # 아이콘 (10개 사이즈 내장)
├── run.bat                       # 소스 직접 실행용 배치
├── update_shortcut.ps1           # 바탕화면 단축키 생성 스크립트
├── PeonPing_Selector_KOR.spec    # PyInstaller 스펙
├── PeonPing_Selector_ENG.spec    # PyInstaller 스펙
├── README.md
├── DEVLOG.md                     # 이 파일
└── dist/
    ├── PeonPing_Selector_KOR.exe # 배포용 (한국어, ~11MB)
    └── PeonPing_Selector_ENG.exe # 배포용 (English, ~11MB)
```
