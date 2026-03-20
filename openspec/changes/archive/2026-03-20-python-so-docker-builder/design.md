## Context

本專案為全新建置，目標是提供一個網頁介面與 CLI 工具，讓開發者能將 Python 專案自動編譯為 `.so` 二進位擴充模組並打包為 Docker image。

核心挑戰在於編譯環境的隔離與可攜性：Cython 編譯需要 GCC、Python header 及目標 Python 版本一致的環境，因此編譯過程在獨立的 builder container 內進行，完成後再以使用者專案內的 `Dockerfile` 建置最終 image。

整體架構分為三層：
- **React 前端**：使用者操作入口，提交建置任務並即時顯示進度
- **FastAPI 後端**：協調建置流程，管理任務，串流建置日誌
- **Docker Build Engine**：在宿主機 Docker daemon 上執行兩階段建置

## Goals / Non-Goals

**Goals:**
- 接受 Git HTTPS URL（支援指定 branch / tag / commit）或本地路徑作為專案來源
- 在 Docker builder container 內完成 Cython 編譯，宿主機無需安裝編譯工具
- 遵守 `.ignorepy` 排除清單，排除的檔案直接複製而不編譯
- 支援 `uv` 與 `requirements.txt` 兩種依賴安裝方式
- 使用專案內的 `Dockerfile` 建置最終 image；`Dockerfile` 以 `COPY . .` 複製已編譯的專案，並執行依賴安裝
- 輸出使用者自訂名稱與 tag 的 Docker image
- 提供 React 網頁介面與 Python CLI（Click）兩種操作方式
- 即時串流建置日誌至前端
- 本地路徑僅允許 `/tmp` 與 `/home/user` 下的目錄
- 提供 Docker Compose 供前後端一鍵啟動

**Non-Goals:**
- 不支援私有 Git 儲存庫（SSH key / token 驗證）
- 不提供 image 推送至 registry 功能
- 不支援非 CPython 的 Python 實作
- 不提供分散式任務佇列（僅單機執行）
- 不提供使用者帳號系統或建置歷史持久化

## Decisions

### D1：兩階段建置流程

**決策**：建置分為兩個獨立步驟：

**Step 1 — 編譯（builder container）**
- 系統動態建置一個臨時 builder image（基於 `python:<version>-slim`，安裝 gcc、cython、uv 等工具）
- 將目標專案複製進 builder container
- 在 container 內執行 Cython 編譯，將 `.py` 轉為 `.so`（`.ignorepy` 中的檔案直接保留）
- 編譯完成後將結果輸出至臨時工作目錄

**Step 2 — 打包（Dockerfile）**
- 使用專案提供的 `Dockerfile` 建置最終 image
- `Dockerfile` 結構由使用者定義，最小範例：
  ```dockerfile
  FROM <base-image>
  COPY . .
  RUN uv sync --frozen   # 或 pip install -r requirements.txt
  EXPOSE <port>
  CMD [...]
  ```
- 系統將編譯後的專案目錄（含 `.so`，不含原始 `.py`）作為 build context，以使用者指定的 image 名稱與 tag 執行 `docker build`

**為何分開而非單一 multi-stage Dockerfile**：使用者已有 `Dockerfile` 定義執行環境，複用它比動態生成等效內容更可靠，使用者可自由調整 `Dockerfile` 而不影響系統邏輯。

---

### D2：後端使用 FastAPI + Server-Sent Events (SSE) 串流日誌

**決策**：後端以 FastAPI 實作，建置日誌透過 SSE 即時推送至前端。

**為何選 SSE 而非 WebSocket**：建置日誌屬單向推送（server → client），SSE 實作更簡單，對防火牆/proxy 相容性更好。

---

### D3：CLI 使用 Click 實作

**決策**：CLI 工具以 Click 實作，直接呼叫後端相同的 Python 服務層函式，可獨立於後端服務運行。

---

### D4：`.ignorepy` 格式採用 gitignore 語法子集

**決策**：每行一個相對路徑或 glob pattern（如 `main.py`、`config/*.py`），匹配的檔案直接複製不編譯。空行與 `#` 開頭的行忽略。

---

### D5：前端使用 Vite + React + TypeScript + Tailwind CSS

---

### D6：本地路徑安全限制

**決策**：後端驗證本地路徑前綴，僅允許 `/tmp` 或 `/home/user` 開頭的絕對路徑目錄，其餘一律拒絕並回傳明確錯誤。

---

### D7：Git 來源支援 branch / tag / commit 指定

**決策**：Git URL 輸入旁提供可選「Ref」欄位，可填入 branch、tag 或 commit SHA。後端以 `git clone --branch <ref>` 或 `git checkout <commit>` 處理，預設為 clone 預設分支。

---

### D8：提供 Docker Compose

**決策**：提供 `docker-compose.yml`，定義 `backend` 與 `frontend` 兩個服務，掛載 `/var/run/docker.sock`、`/tmp`、`/home/user` 讓後端正常運作。

---

### D9：專案結構

```
/
├── backend/
│   ├── api/          # HTTP 路由
│   ├── services/     # 業務邏輯（compiler, docker builder 等）
│   └── cli.py        # Click CLI 入口
├── frontend/
│   └── src/
├── docker/           # builder image Dockerfile 與相關腳本
└── docker-compose.yml
```

## Risks / Trade-offs

**[風險] 缺少 Dockerfile**
→ 若專案未提供 `Dockerfile`，Step 2 無法執行。
→ 緩解：系統在建置前檢查 `Dockerfile` 是否存在，若不存在則提前報錯並告知使用者。

**[風險] Docker daemon 掛載問題**
→ 後端需能呼叫宿主機 Docker daemon（掛載 `/var/run/docker.sock`）。Docker Compose 已包含此掛載。

**[風險] 本地路徑安全性**
→ 限制白名單前綴（`/tmp`、`/home/user`），後端在接受請求前驗證。

**[風險] Python 版本偵測**
→ 從 `pyproject.toml`、`.python-version` 或 `runtime.txt` 偵測 builder stage 使用的 Python 版本，無法偵測時預設 `3.11` 並在日誌中提示。

**[Trade-off] 單機同步執行**
→ 同一時間僅處理一個建置任務，可接受（個人/小團隊工具）。

## Migration Plan

本變更為全新功能，無需遷移。

部署步驟：
1. 確認宿主機已安裝 Docker 與 Docker Compose
2. 執行 `docker compose up` 一鍵啟動前後端
3. CLI：`pip install -e .` 或 `uv tool install .` 後執行 `pysobuilder`

## Open Questions

（無待解決問題）
