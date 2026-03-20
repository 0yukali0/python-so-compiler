## Why

Python 原始碼通常以明文形式發佈，容易暴露智慧財產。本變更提供一個工具（網頁介面 + CLI），讓使用者透過 Git HTTPS 連結或本地路徑指定 Python 專案，系統自動在隔離的 Docker 環境中將 Python 檔案編譯為二進位 `.so` 擴充模組（透過 CPython + Cython + GCC），再以 multi-stage build 將編譯成果打包進最終 Docker image，省去手動設定編譯工具鏈的麻煩。

## What Changes

- 新增 React 前端，供使用者輸入 Git HTTPS URL 或本地專案路徑、自訂 image 名稱與 tag，並監控建置進度
- 新增 Python CLI 工具，允許透過指令列直接執行編譯與打包流程，並支援指定輸出 image 名稱與 tag
- 新增 Python 後端（FastAPI），協調整個建置流程
- 編譯流程採用 Docker multi-stage build：
  1. **Builder stage**：安裝 GCC、CPython、Cython、uv 等編譯工具，將目標專案複製進容器並執行 `.py` → `.so` 編譯
  2. **Final stage**：以專案原本定義的 base image 為基礎，僅將已編譯的 `.so` 檔與必要執行期依賴複製進來，不含任何編譯工具
- 支援 `.ignorepy` 慣例：列在該檔案中的 Python 檔案將直接複製而不編譯
- 依賴安裝支援 `uv`（偵測到 `pyproject.toml` / `uv.lock` 時）以及 `requirements.txt`（pip 後備方案）
- 使用者可自訂輸出 Docker image 名稱（name）與版本標籤（tag）

## Capabilities

### New Capabilities

- `project-source-input`：接受 Git HTTPS URL 或本地端 Python 專案路徑作為輸入來源
- `python-so-compiler`：在 Docker builder container 中使用 Cython + GCC 將 `.py` 編譯為 `.so`，並遵守 `.ignorepy` 排除清單
- `dependency-installer`：在 builder stage 內偵測並透過 `uv` 或 `pip`/`requirements.txt` 安裝編譯期與執行期依賴
- `docker-image-builder`：執行 multi-stage Docker build，產出僅含已編譯成果的最終 image，支援使用者自訂 image 名稱與 tag
- `build-status-ui`：React 前端，提供建置提交表單（來源輸入、image 名稱、tag）、即時建置日誌串流及 Docker image 下載連結
- `cli-runner`：CLI 工具，允許使用者透過指令列執行完整流程，支援 `--source`、`--image-name`、`--tag` 等參數

### Modified Capabilities

## Impact

- 新服務：Python 後端（FastAPI）提供建置 API 端點與建置日誌串流（SSE 或 WebSocket）
- 新工具：Python CLI（Typer）供指令列使用
- 新服務：React 前端（Vite + React）提供網頁操作介面
- 執行期所需外部工具：`docker`（宿主機），GCC / Cython / uv 均在 builder container 內，不需宿主機預裝
- 無任何現有程式碼異動，屬全新功能新增
