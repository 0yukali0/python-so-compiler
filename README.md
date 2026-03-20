# PySOBuilder

將 Python 專案的 `.py` 檔案編譯為 `.so` 二進位擴充套件（透過 Cython + GCC），並打包成 Docker image。

支援 Git HTTPS URL 或本地路徑作為來源，提供網頁 UI 與 CLI 兩種操作方式。

---

## 運作原理

```
來源（Git URL / 本地路徑）
        │
        ▼
  [Step 1] 取得原始碼
        │
        ▼
  [Step 2] 啟動 Builder 容器（gcc + cython + uv）
           ├─ 安裝依賴（uv / pip）
           └─ 編譯 .py → .so（排除 .ignorepy 中的檔案）
        │
        ▼
  [Step 3] 以專案的 Dockerfile 建置最終 image
           └─ 將編譯結果 COPY 進去
```

---

## 前置需求

- Docker（主機上必須有 `docker` 指令）
- [uv](https://docs.astral.sh/uv/)（本地執行 CLI 時需要）

---

## 專案結構要求

目標 Python 專案必須包含：

| 檔案 | 說明 |
|------|------|
| `Dockerfile` | 定義最終 image 的執行環境 |
| `.ignorepy` | 列出**不**編譯的 `.py` 檔案（每行一個，支援路徑與 glob） |
| `uv.lock` 或 `requirements.txt` | 依賴清單（二選一） |

**.ignorepy 範例：**
```
# 不編譯這些檔案
manage.py
wsgi.py
asgi.py
**/migrations/*.py
```

> `.ignorepy` 不存在時建置會直接失敗。

---

## 快速開始（網頁 UI）

```bash
docker compose up --build
```

開啟瀏覽器：`http://localhost:5173`

填入來源、image 名稱後點擊「開始建置」，即可即時查看建置日誌。

---

## CLI 使用方式

### 安裝

```bash
uv sync
```

### 指令格式

```
pysobuilder build [OPTIONS]

必填：
  --source TEXT       Git HTTPS URL 或本地路徑
  --image-name TEXT   輸出 Docker image 名稱

選填：
  --ref TEXT          Git branch、tag 或 commit SHA
  --subdir TEXT       來源中的子目錄路徑（Python 專案所在位置）
  --tag TEXT          Image tag（預設：latest）
```

### 範例

**使用 Git URL：**
```bash
uv run pysobuilder build \
  --source https://github.com/your-org/your-repo \
  --image-name my-app \
  --tag v1.0.0
```

**指定 branch / tag / commit：**
```bash
uv run pysobuilder build \
  --source https://github.com/your-org/your-repo \
  --ref develop \
  --image-name my-app
```

**使用本地路徑：**
```bash
uv run pysobuilder build \
  --source /home/user/my-project \
  --image-name my-app
```

**Python 專案在子目錄中（Monorepo）：**
```bash
uv run pysobuilder build \
  --source https://github.com/your-org/monorepo \
  --subdir services/api \
  --image-name api-service \
  --tag v2.0
```

> 若 `--subdir` 指定的目錄不存在，會自動 fallback 至根目錄並顯示警告，不會中斷建置。

---

## 本地路徑限制

基於安全性考量，本地路徑僅允許以下前綴：

- `/tmp`
- `/home/user`

---

## 執行單元測試

```bash
uv run pytest tests/ -v
```

---

## 架構說明

```
python-so-compiler/
├── backend/
│   ├── api/
│   │   ├── build.py        # POST /api/build
│   │   └── logs.py         # GET /api/build/{id}/logs（SSE）
│   ├── services/
│   │   ├── source.py       # 取得原始碼（clone / 本地複製）
│   │   ├── compiler.py     # 建置 builder 容器、執行 Cython 編譯
│   │   ├── docker_builder.py  # 建置最終 Docker image
│   │   ├── build_pipeline.py  # 串接以上三個步驟
│   │   ├── ignorepy.py     # 解析 .ignorepy
│   │   ├── version_detector.py  # 偵測 Python 版本
│   │   └── dependency_installer.py  # 產生依賴安裝指令
│   ├── cli.py              # Click CLI 入口
│   └── main.py             # FastAPI 應用程式
├── frontend/               # React + Vite + TypeScript + Tailwind
├── docker/
│   ├── backend.Dockerfile
│   └── builder.Dockerfile  # 編譯用容器範本
├── docker-compose.yml
└── pyproject.toml
```

---

## 環境變數

| 變數 | 說明 | 預設 |
|------|------|------|
| `PYTHONUNBUFFERED` | 讓日誌即時輸出 | `1`（已設定於 compose） |
