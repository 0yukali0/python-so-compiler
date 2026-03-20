## 1. 後端服務層

- [x] 1.1 更新 `backend/services/source.py`：`prepare_source()` 新增 `subdir: str | None = None` 參數；加入 subdir 格式驗證（只允許 `^[a-zA-Z0-9_\-][a-zA-Z0-9_\-/]*$`，格式不合法直接拋出 `SourceError`）
- [x] 1.2 實作 subdir 路徑解析：`work_dir / subdir`，若存在則返回子目錄路徑；不存在則 fallback 至根目錄並以 `[warn]` 日誌告知

## 2. 後端 Pipeline 與 API

- [x] 2.1 更新 `backend/services/build_pipeline.py`：`run_pipeline()` 新增 `subdir: str | None = None` 參數，傳遞給 `prepare_source()`，並在日誌中顯示實際使用的專案目錄
- [x] 2.2 更新 `backend/api/build.py`：`BuildRequest` model 新增 `subdir: str | None = None` 欄位，傳遞給 `run_pipeline()`

## 3. CLI

- [x] 3.1 更新 `backend/cli.py`：新增 `--subdir` option（選填，預設 None），傳遞給 `run_pipeline()`

## 4. 前端

- [x] 4.1 更新 `frontend/src/api.ts`：`BuildRequest` 介面新增 `subdir?: string` 欄位
- [x] 4.2 更新 `frontend/src/components/BuildForm.tsx`：新增「子目錄」選填輸入欄位，提交時帶入 `subdir`（空字串時不傳）

## 5. 測試

- [x] 5.1 更新 `tests/test_source.py`：新增 subdir 格式驗證測試、subdir 存在時返回子目錄路徑、subdir 不存在時 fallback 至根目錄
- [x] 5.2 手動驗收：使用含子目錄的測試專案執行 `pysobuilder build --source ... --subdir <path>`，確認編譯路徑正確
