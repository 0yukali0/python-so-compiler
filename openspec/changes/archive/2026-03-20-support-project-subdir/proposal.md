## Why

許多 Git 儲存庫的 Python 專案並不位於根目錄（如 monorepo 或含多個子專案的儲存庫），目前系統預設以整個儲存庫根目錄作為專案來源，無法處理此類情況。新增 `subdir` 參數讓使用者指定子目錄，使工具能正確定位並編譯目標 Python 專案。

## What Changes

- `project-source-input`：clone 或複製來源後，允許使用者透過 `subdir` 參數指定子目錄作為實際的專案根目錄；若指定的子目錄不存在則報錯
- `cli-runner`：新增 `--subdir` 選項
- `build-status-ui`：建置表單新增「子目錄」選填欄位

## Capabilities

### New Capabilities

### Modified Capabilities

- `project-source-input`：新增 `subdir` 參數，clone / 複製完成後將工作目錄切換至指定子目錄，後續流程以該子目錄為專案根目錄
- `cli-runner`：新增 `--subdir` 選項傳遞給 pipeline
- `build-status-ui`：表單新增選填的「子目錄」輸入欄位

## Impact

- `backend/services/source.py`：`prepare_source()` 新增 `subdir: str | None` 參數
- `backend/services/build_pipeline.py`：`run_pipeline()` 新增 `subdir` 參數
- `backend/api/build.py`：`BuildRequest` model 新增 `subdir` 選填欄位
- `backend/cli.py`：新增 `--subdir` option
- `frontend/src/components/BuildForm.tsx`：新增子目錄輸入欄位
- `frontend/src/api.ts`：`BuildRequest` 介面新增 `subdir` 欄位
