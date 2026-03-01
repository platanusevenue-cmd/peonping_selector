# PeonPing Voice Pack Selector

A standalone GUI tool to browse, install, and switch [PeonPing](https://github.com/PeonPing) voice packs for Claude Code — no Python installation required.

**Claude Code hooks are installed automatically on first launch.** Just run the exe, pick a voice pack, and restart Claude Code.

---

## Credits & Acknowledgements

This tool would not exist without the incredible work of **[PeonPing](https://github.com/PeonPing)**, the original creator of the PeonPing voice pack system for Claude Code.

All voice pack content, the registry, and the underlying hook system are the work of the PeonPing project and its community contributors.
A heartfelt thank you to everyone who has created and shared voice packs at [peonping.com](https://www.peonping.com). 🙏

> Original project: **[https://github.com/PeonPing](https://github.com/PeonPing)**

This repository is an unofficial companion tool built on top of their work, created simply to make it easier to manage voice packs through a standalone executable — no Python setup needed.

---

## What This Tool Does

PeonPing adds sound notifications to your Claude Code sessions using customizable voice packs.
This selector gives you a convenient desktop GUI to manage those packs:

| Feature | Description |
|---------|-------------|
| ⚡ Hook auto-install | On first launch, automatically writes `peon_hook.js` and registers Claude Code hooks |
| 📋 Browse | Fetches the live registry — new packs from the server appear automatically |
| ⬇️ Install | Download any pack with a single click |
| ▶️ Activate | Switch your active voice pack instantly |
| 🔊 Preview | Listen to a random sound before installing |
| 🎵 Per-sound play | Play individual sounds from the detail view |
| 🗑️ Remove | Uninstall packs you no longer need |

---

## Download

Pre-built standalone executables — just download and run:

| Version | File |
|---------|------|
| 🇰🇷 Korean UI | [PeonPing_Selector_KOR.exe](dist/PeonPing_Selector_KOR.exe) |
| 🇺🇸 English UI | [PeonPing_Selector_ENG.exe](dist/PeonPing_Selector_ENG.exe) |

> No installation required. Just run the `.exe` directly.

---

## Quick Start

```
1. Run  PeonPing_Selector_KOR.exe
         └─ Claude Code hooks installed automatically on first launch

2. In the app: select a voice pack → ⬇ Install → ▶ Activate

3. Restart Claude Code

4. Done — sounds play on every task start, completion, error, etc.
```

---

## Requirements

| Item | Notes |
|------|-------|
| **Windows 10** or later | — |
| **[Claude Code](https://github.com/anthropics/claude-code)** | Must be installed |
| **Node.js** | Required to run the hook script. Claude Code already includes it — no separate install needed. |
| **Internet connection** | For downloading voice packs from the registry |

> **No Python required.** The `.exe` is fully self-contained.
>
> **PeonPing does not need to be pre-installed.** This tool handles hook registration automatically.

---

## How It Works

On first launch, the selector automatically:

1. Creates `~/.claude/hooks/peon-ping/peon_hook.js`
   — a Node.js script that listens to Claude Code hook events and plays the matching sound

2. Registers the hook for these Claude Code events in `~/.claude/settings.json`:

| Claude Code Event | Sound Category |
|-------------------|---------------|
| `SessionStart` | session.start |
| `UserPromptSubmit` | task.acknowledge |
| `Stop` | task.complete |
| `PostToolUseFailure` | task.error |
| `Notification` | input.required / user.spam |

3. After you install and activate a voice pack, restart Claude Code — the hook picks up the active pack from `~/.claude/hooks/peon-ping/config.json` and plays sounds automatically.

The hook button in the header (`✓ Hook Active` / `⚡ Install Hook`) lets you manually re-install or remove hooks at any time.

---

## How to Build from Source

```bash
# Install dependencies
pip install pyinstaller pillow

# Korean version (uses spec file)
python -m PyInstaller PeonPing_Selector_KOR.spec

# English version
python -m PyInstaller PeonPing_Selector_ENG.spec
```

Or with explicit flags:

```bash
pyinstaller --onefile --windowed --name "PeonPing_Selector_KOR" \
  --icon="favicon.ico" --add-data="favicon.ico;." peonping_selector.py
```

---

*This is an unofficial third-party tool. All voice pack content belongs to their respective authors.*

---
---

# PeonPing 보이스팩 셀렉터

[PeonPing](https://github.com/PeonPing) 보이스팩을 탐색·설치·전환할 수 있는 **단독형 GUI 툴**입니다.
Python 설치 없이 exe 파일만으로 바로 실행 가능합니다.

**Claude Code 훅은 첫 실행 시 자동으로 설치됩니다.** exe를 실행하고 보이스팩을 고른 다음 Claude Code만 재시작하면 됩니다.

---

## 원제작자에 대하여

이 툴은 **[PeonPing](https://github.com/PeonPing)** — Claude Code를 위한 보이스팩 시스템을 최초로 만들어주신 분의 놀라운 작업이 있었기에 가능했습니다.

모든 보이스팩 콘텐츠, 레지스트리, 훅 시스템은 PeonPing 프로젝트와 커뮤니티 기여자분들의 산물입니다.
[peonping.com](https://www.peonping.com)에서 보이스팩을 제작하고 공유해주신 모든 분들께 진심으로 감사드립니다. 🙏

> 원본 프로젝트: **[https://github.com/PeonPing](https://github.com/PeonPing)**

이 저장소는 그분들의 작업 위에 만들어진 비공식 서드파티 도구입니다.
보이스팩을 보다 편리하게 관리할 수 있도록, Python 설치 없이 바로 쓸 수 있는 **단독형 exe 파일**로 제작하였습니다.

---

## 주요 기능

| 기능 | 설명 |
|------|------|
| ⚡ 훅 자동 설치 | 첫 실행 시 `peon_hook.js` 생성 및 Claude Code 훅 자동 등록 |
| 📋 검색·탐색 | 서버 레지스트리를 실시간으로 불러와 신규 팩을 자동 표시 |
| ⬇️ 설치 | 클릭 한 번으로 보이스팩 다운로드 |
| ▶️ 활성화 | 원하는 보이스팩으로 즉시 전환 |
| 🔊 미리듣기 | 설치 전 랜덤 사운드 청취 |
| 🎵 개별 재생 | 상세 화면에서 각 사운드를 개별 재생 |
| 🗑️ 삭제 | 필요 없어진 팩 제거 |

---

## 다운로드

빌드된 단독형 exe 파일 — 다운로드 후 바로 실행:

| 버전 | 파일 |
|------|------|
| 🇰🇷 한국어 | [PeonPing_Selector_KOR.exe](dist/PeonPing_Selector_KOR.exe) |
| 🇺🇸 English | [PeonPing_Selector_ENG.exe](dist/PeonPing_Selector_ENG.exe) |

> 별도 설치 불필요. `.exe` 파일을 그냥 실행하면 됩니다.

---

## 빠른 시작

```
1. PeonPing_Selector_KOR.exe 실행
         └─ 첫 실행 시 Claude Code 훅 자동 설치

2. 앱에서 보이스팩 선택 → ⬇ 설치 → ▶ 활성화

3. Claude Code 재시작

4. 완료 — 이후 작업 시작·완료·오류 등에서 소리 재생
```

---

## 실행 환경

| 항목 | 비고 |
|------|------|
| **Windows 10** 이상 | — |
| **[Claude Code](https://github.com/anthropics/claude-code)** | 설치 필수 |
| **Node.js** | 훅 스크립트 실행에 필요. Claude Code에 이미 포함되어 있어 **별도 설치 불필요** |
| **인터넷 연결** | 레지스트리에서 보이스팩 다운로드 시 필요 |

> **Python 불필요.** `.exe`는 완전한 단독 실행 파일입니다.
>
> **PeonPing 사전 설치 불필요.** 훅 등록은 이 툴이 자동으로 처리합니다.

---

## 동작 원리

첫 실행 시 셀렉터가 자동으로 수행하는 작업:

1. `~/.claude/hooks/peon-ping/peon_hook.js` 생성
   — Claude Code 훅 이벤트를 수신하여 해당 사운드를 재생하는 Node.js 스크립트

2. `~/.claude/settings.json`에 다음 이벤트 훅 등록:

| Claude Code 이벤트 | 사운드 카테고리 |
|-------------------|---------------|
| `SessionStart` | session.start |
| `UserPromptSubmit` | task.acknowledge |
| `Stop` | task.complete |
| `PostToolUseFailure` | task.error |
| `Notification` | input.required / user.spam |

3. 보이스팩을 설치·활성화한 뒤 Claude Code를 재시작하면, 훅이 `~/.claude/hooks/peon-ping/config.json`에서 활성 팩을 읽어 자동으로 소리를 재생합니다.

헤더의 훅 버튼(`✓ 훅 설치됨` / `⚡ 훅 설치`)을 통해 언제든 훅을 수동 재설치하거나 제거할 수 있습니다.

---

## 소스에서 직접 빌드하기

```bash
# 의존성 설치
pip install pyinstaller pillow

# 한국어 버전 (spec 파일 사용)
python -m PyInstaller PeonPing_Selector_KOR.spec

# 영어 버전
python -m PyInstaller PeonPing_Selector_ENG.spec
```

또는 직접 플래그 지정:

```bash
pyinstaller --onefile --windowed --name "PeonPing_Selector_KOR" \
  --icon="favicon.ico" --add-data="favicon.ico;." peonping_selector.py
```

---

*이 툴은 비공식 서드파티 도구입니다. 보이스팩의 저작권은 각 제작자에게 있습니다.*
