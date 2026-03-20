## 1. 專案基礎結構

- [x] 1.1 建立專案目錄結構（`backend/`、`frontend/`、`docker/`）
- [x] 1.2 建立後端 `pyproject.toml`（FastAPI、Click、uvicorn 等依賴）
- [x] 1.3 建立前端 Vite + React + TypeScript 專案（`npm create vite`）
- [x] 1.4 加入 Tailwind CSS 至前端
- [x] 1.5 建立 `docker-compose.yml`（backend、frontend 兩個服務，掛載 `/var/run/docker.sock`、`/tmp`、`/home/user`）

## 2. 後端核心服務層

- [x] 2.1 實作 `services/source.py`：接受 Git HTTPS URL（含 ref 支援）或本地路徑，回傳本地工作目錄路徑；本地路徑白名單驗證（僅允許 `/tmp`、`/home/user`）
- [x] 2.2 實作 `services/version_detector.py`：從 `pyproject.toml`、`.python-version` 偵測 Python 版本，預設 `3.11`
- [x] 2.3 實作 `services/ignorepy.py`：讀取並解析 `.ignorepy` 檔案（路徑 + glob pattern）；若不存在則拋出錯誤
- [x] 2.4 實作 `services/compiler.py`：動態產生 builder Dockerfile，建置 builder image，在 container 內執行 Cython 編譯，依據 `.ignorepy` 規則複製或編譯各 `.py` 檔，輸出編譯結果至臨時目錄
- [x] 2.5 實作 `services/dependency_installer.py`：偵測 `uv.lock` 或 `requirements.txt`，產生對應的安裝指令嵌入 builder Dockerfile
- [x] 2.6 實作 `services/docker_builder.py`：以編譯後目錄為 build context，使用專案 `Dockerfile` 執行 `docker build -t <name>:<tag>`；若 `Dockerfile` 不存在則拋出錯誤
- [x] 2.7 實作 `services/build_pipeline.py`：串接 source → ignorepy 驗證 → version detect → compile → docker build 完整流程，產生日誌事件 generator

## 3. 後端 API

- [x] 3.1 實作 `api/build.py`：`POST /api/build` 接收建置參數（source、ref、image_name、tag）
- [x] 3.2 實作 `api/logs.py`：`GET /api/build/{task_id}/logs` SSE 端點，串流建置日誌至前端
- [x] 3.3 建立 `main.py`：FastAPI app 入口，掛載路由，設定 CORS

## 4. CLI 工具

- [x] 4.1 實作 `cli.py`：Click CLI 入口，定義 `pysobuilder build` 指令
- [x] 4.2 加入 `--source`、`--ref`、`--image-name`、`--tag` 參數（`--image-name` 必填，`--tag` 預設 `latest`）
- [x] 4.3 CLI 直接呼叫 `services/build_pipeline.py`，即時輸出日誌至終端機
- [x] 4.4 在 `pyproject.toml` 中設定 CLI entry point（`pysobuilder = "backend.cli:cli"`）

## 5. Builder Docker image

- [x] 5.1 建立 `docker/builder.Dockerfile`：基於 `python:<version>-slim`，安裝 gcc、cython、uv
- [x] 5.2 建立編譯腳本 `docker/compile.sh`：遍歷專案 `.py` 檔，依 `.ignorepy` 規則決定編譯或直接複製，移除已編譯的 `.py` 原始碼

## 6. 前端實作

- [x] 6.1 建立 `BuildForm` 元件：來源類型切換（Git URL / 本地路徑）、ref 欄位、image 名稱、tag 欄位，表單驗證
- [x] 6.2 建立 `BuildLog` 元件：SSE 連線、即時日誌顯示、自動捲動至底部、建置成功/失敗狀態顯示、連線中斷提示與重連按鈕
- [x] 6.3 建立 API client（`src/api.ts`）：封裝 `POST /api/build` 與 SSE 連線邏輯
- [x] 6.4 組合主頁面：整合 `BuildForm` 與 `BuildLog`，管理建置流程狀態

## 7. 測試與驗收

- [x] 7.1 撰寫後端 `services/source.py` 的單元測試（URL clone、本地路徑白名單驗證）
- [x] 7.2 撰寫後端 `services/ignorepy.py` 的單元測試（glob 匹配、不存在回傳錯誤）
- [x] 7.3 撰寫後端 `services/version_detector.py` 的單元測試（各版本偵測情境）
- [x] 7.4 以範例 Python 專案進行端對端測試：Git URL → 編譯 → docker build → image 可正常執行
- [x] 7.5 以本地路徑進行端對端測試：本地路徑 → 編譯 → docker build → image 可正常執行
- [x] 7.6 CLI 端對端測試：`pysobuilder build` 完整流程驗收
