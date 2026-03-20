## Context

目前 `prepare_source()` 回傳 clone 或複製後的完整儲存庫根目錄，後續所有流程（`.ignorepy` 偵測、Python 版本偵測、編譯）均以此目錄為基礎。當使用者的 Python 專案位於子目錄時，這些偵測與編譯動作會找不到正確的設定檔與 Python 檔案。

此變更為小範圍的 pipeline 參數傳遞，不涉及新的外部依賴或架構改變。

## Goals / Non-Goals

**Goals:**
- `prepare_source()` 支援 `subdir` 參數，在 clone/複製後返回子目錄路徑
- 若 `subdir` 未指定或指定的子目錄不存在，則以儲存庫根目錄作為專案目錄（與原有行為相同）
- `subdir` 只允許簡單的相對路徑格式：`dir` 或 `dir/subdir/...`，禁止 `..`、`.`、絕對路徑等特殊字元
- CLI 與 Web UI 均可傳入 subdir
- 本地路徑來源同樣支援 subdir

**Non-Goals:**
- 不支援同時指定多個子目錄
- 不自動偵測子目錄（需使用者明確指定）

## Decisions

### D1：subdir 在 prepare_source() 內處理

**決策**：`prepare_source()` 接收 `subdir: str | None`，在返回路徑前將其解析為 `work_dir / subdir`。若子目錄存在則返回子目錄路徑；若不存在（或 subdir 為 None）則 fallback 至根目錄，並在建置日誌中提示實際使用的目錄。

### D2：subdir 格式驗證

**決策**：接受前先以正規表示式驗證 `subdir` 格式，只允許英數字、`-`、`_`、`/` 組合的相對路徑（`^[a-zA-Z0-9_\-][a-zA-Z0-9_\-/]*$`），明確禁止 `..`、`.`、開頭為 `/` 或包含特殊字元的輸入。格式不合法時直接報錯（不 fallback）。

## Risks / Trade-offs

**[Trade-off] subdir 不存在時 fallback 而非報錯**
→ 使用者若打錯子目錄名稱，系統會 fallback 至根目錄。透過日誌警告訊息告知實際使用的目錄，讓使用者能察覺。

## Migration Plan

向後相容：`subdir` 為選填參數，預設 `None`，現有呼叫不受影響。

## Open Questions

（無）
