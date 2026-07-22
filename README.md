# 🏆 LoL Champion Shard Manager (리그 오브 레전드 챔피언 파편 자동 정리기)

<div align="center">

![Python Version](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python&logoColor=white)
![Conda](https://img.shields.io/badge/Conda-lol--cleaner-green?style=for-the-badge&logo=anaconda&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1.3-green?style=for-the-badge&logo=flask&logoColor=white)
![League of Legends](https://img.shields.io/badge/League%20of%20Legends-LCU%20API-gold?style=for-the-badge&logo=leagueoflegends&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-orange?style=for-the-badge)

**리그 오브 레전드 클라이언트와 연동하여 보유 중인 챔피언 파편을 한눈에 조회하고,  
추출(파편 분해) 및 업그레이드(영구 획득)를 클릭 한 번으로 자동 처리해 주는 웹 애플리케이션입니다.**

[기능 소개](#-주요-기능) • [빠른 시작](#-빠른-시작-quick-start) • [의존성 패키지](#-개발-환경--의존성-environment--dependencies) • [사용 방법](#-사용-방법) • [프로젝트 구조](#-프로젝트-구조)

---

</div>

<br>

## ✨ 주요 기능

- 🔍 **LCU (League Client Update) 자동 감지**
  - 실행 중인 리그 오브 레전드 클라이언트의 `lockfile`을 실시간으로 읽어 포트 및 보안 토큰을 자동으로 인증합니다.
- 💰 **파편 추출 (Disenchant) 및 파랑 정수(BE) 계산**
  - 이미 보유한 챔피언 파편 또는 중복 파편을 자동 분류하여 예상 획득 파랑 정수(Blue Essence)를 사전에 계산합니다.
- 🔓 **미보유 챔피언 영구 획득 (Upgrade)**
  - 미보유 챔피언 파편을 보유 파랑 정수로 할인된 가격에 간편하게 업그레이드합니다.
- 🎨 **프리미엄 League 테마 UI**
  - Dark & Gold 고품격 인게임 스타일 디자인과 실시간 진행 로그 트래킹 시스템을 제공합니다.
- ⚡ **원클릭 자동 실행 스크립트**
  - `run_server.bat` 파일 더블 클릭 하나로 Conda 환경 설정부터 서버 가동까지 한 번에 완료됩니다.

<br>

## 🚀 빠른 시작 (Quick Start)

### 1. 사전 요구 사항 (Prerequisites)
- **Windows OS**
- **Anaconda** 또는 **Miniconda**
- **리그 오브 레전드 클라이언트 실행 중** (로그인 상태)

### 2. 설치 및 Conda 환경 생성 (Installation)
```bash
git clone https://github.com/ki-menu/lol-champion-shard-manager.git
cd lol-champion-shard-manager

# environment.yml을 사용하여 lol-cleaner 환경 생성
conda env create -f environment.yml

# Conda 환경 활성화
conda activate lol-cleaner
```

### 3. 서버 실행 (Run Server)

#### 🔹 방법 A: 더블 클릭 실행 (가장 추천)
프로젝트 폴더 내의 **`run_server.bat`** 파일을 더블 클릭합니다.
- 배치 파일이 Conda 환경(`lol-cleaner`)을 자동으로 활성화하여 서버를 시작합니다.

#### 🔹 방법 B: 터미널 직접 실행
```bash
conda activate lol-cleaner
python server.py
```

### 4. 웹 브라우저 접속
서버 실행 후 브라우저를 열고 아래 주소로 접속합니다:
👉 **[http://localhost:8000](http://localhost:8000)**

<br>

## 📦 개발 환경 & 의존성 (Environment & Dependencies)

본 프로젝트는 `environment.yml`에 명시된 Conda 가상환경(`lol-cleaner`)을 기반으로 동작합니다.

### 📜 `environment.yml` 내용
```yaml
name: lol-cleaner
channels:
  - defaults
dependencies:
  - python=3.10
  - pip
  - pip:
      - flask==3.1.3
      - werkzeug==3.1.8
      - jinja2==3.1.6
      - click==8.4.2
      - itsdangerous==2.2.0
      - markupsafe==3.0.3
      - blinker==1.9.0
      - colorama==0.4.6
```

#### 주요 모듈 역할:
- **`Flask`**: 로컬 웹 API 서버 및 프론트엔드 정적 파일 서빙
- **`Werkzeug` / `Jinja2`**: Flask 웹 엔진 프레임워크 핵심 컴포넌트

<br>

## 🛠️ 사용 방법

1. **리그 오브 레전드 클라이언트에 로그인**합니다.
2. `run_server.bat`를 실행하여 서버를 켭니다.
3. 브라우저에서 `http://localhost:8000`에 접속하면 우측 상단 상태 창에 `연결됨 (Connected)` 표시가 나타납니다.
4. **[파편 검색/새로고침]** 버튼을 누르면 인벤토리의 챔피언 파편 목록이 불러와집니다.
5. 추출하거나 영구 획득할 항목을 선택한 후 **[일괄 처리 시작]** 버튼을 누르면 작업이 자동 진행됩니다.

<br>

## 📂 프로젝트 구조

```
lol-champion-shard-manager/
├── index.html         # 프리미엄 웹 인터페이스 (HTML5 / Vanilla CSS / JS)
├── server.py          # Flask 백엔드 서버 & LCU REST API 연동 엔진
├── environment.yml    # Conda 가상환경 패키지 설정 파일
├── run_server.bat     # Windows 자동 실행 배치 파일 (CMD 한글 문제 해결)
├── run_server.ps1     # PowerShell 전용 실행 스크립트
├── .gitignore         # Git 무시 파일 목록
└── README.md          # 프로젝트 안내 문서
```

<br>

## 📡 API 엔드포인트

| Method | Endpoint | 설명 |
| :--- | :--- | :--- |
| `GET` | `/` | 웹 대시보드 UI (`index.html`) 제공 |
| `GET` | `/api/status` | LCU 클라이언트 연결 상태 및 소환사 정보 확인 |
| `GET` | `/api/shards` | 보유 중인 챔피언 파편 및 보유 챔피언 목록 조회 |
| `POST` | `/api/process` | 파편 추출(Disenchant) 및 영구 획득(Upgrade) 일괄 요청 |

<br>

## ⚠️ 공지 및 주의사항 (Disclaimer)

- 본 프로젝트는 개인 편의를 위해 제작된 오픈소스 도구이며, **Riot Games**와 공식적으로 연관되어 있지 않습니다.
- 롤 클라이언트 공식 LCU(League Client Update) API 표준 규격을 준수하여 안전하게 작동합니다.

<br>

## 📄 라이선스 (License)

본 프로젝트는 [MIT License](LICENSE)에 따라 자유롭게 수정 및 배포가 가능합니다.
