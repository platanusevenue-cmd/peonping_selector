# PeonPing Voice Pack Selector

A standalone GUI tool to browse, install, and switch [PeonPing](https://github.com/PeonPing) voice packs for Claude Code — no Python installation required.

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

## Requirements

- **Windows 10** or later
- **[Claude Code](https://github.com/anthropics/claude-code)** with PeonPing installed
  - Install PeonPing first: [https://github.com/PeonPing](https://github.com/PeonPing)

---

## How to Build from Source

```bash
# Install dependencies
pip install pyinstaller pillow

# Korean version
pyinstaller --onefile --windowed --name "PeonPing_Selector_KOR" --icon="favicon.ico" --add-data="favicon.ico;." peonping_selector.py

# English version
pyinstaller --onefile --windowed --name "PeonPing_Selector_ENG" --icon="favicon.ico" --add-data="favicon.ico;." peonping_selector_en.py
```

---

*This is an unofficial third-party tool. All voice pack content belongs to their respective authors.*

---
---

# PeonPing 보이스팩 셀렉터

[PeonPing](https://github.com/PeonPing) 보이스팩을 탐색·설치·전환할 수 있는 **단독형 GUI 툴**입니다.
Python 설치 없이 exe 파일만으로 바로 실행 가능합니다.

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

## 실행 환경

- **Windows 10** 이상
- PeonPing이 설치된 **[Claude Code](https://github.com/anthropics/claude-code)**
  - PeonPing 먼저 설치: [https://github.com/PeonPing](https://github.com/PeonPing)

---

## 소스에서 직접 빌드하기

```bash
# 의존성 설치
pip install pyinstaller pillow

# 한국어 버전
pyinstaller --onefile --windowed --name "PeonPing_Selector_KOR" --icon="favicon.ico" --add-data="favicon.ico;." peonping_selector.py

# 영어 버전
pyinstaller --onefile --windowed --name "PeonPing_Selector_ENG" --icon="favicon.ico" --add-data="favicon.ico;." peonping_selector_en.py
```

---

*이 툴은 비공식 서드파티 도구입니다. 보이스팩의 저작권은 각 제작자에게 있습니다.*
