## MODIFIED Requirements

### Requirement: 接受 Git HTTPS URL 作為專案來源
系統 SHALL 接受使用者提供的 Git HTTPS URL，clone 該儲存庫至臨時工作目錄，並在指定 `subdir` 時將工作目錄切換至該子目錄以供後續建置流程使用。

#### Scenario: 成功 clone 預設分支
- **WHEN** 使用者提供有效的 Git HTTPS URL，未指定 ref
- **THEN** 系統 clone 該儲存庫的預設分支至臨時目錄，並繼續建置流程

#### Scenario: 指定 branch 或 tag
- **WHEN** 使用者提供有效的 Git HTTPS URL 並指定 branch 名稱或 tag 名稱
- **THEN** 系統以 `git clone --branch <ref>` clone 指定的 branch 或 tag

#### Scenario: 指定 commit SHA
- **WHEN** 使用者提供有效的 Git HTTPS URL 並指定完整 commit SHA
- **THEN** 系統 clone 儲存庫後執行 `git checkout <commit>`，切換至指定 commit

#### Scenario: 無效的 Git URL
- **WHEN** 使用者提供的 URL 無法被 git clone（格式錯誤、repo 不存在等）
- **THEN** 系統回傳錯誤訊息，說明 clone 失敗原因，建置流程中止

#### Scenario: 指定不存在的 ref
- **WHEN** 使用者指定的 branch、tag 或 commit 不存在於儲存庫中
- **THEN** 系統回傳錯誤訊息說明指定的 ref 不存在，建置流程中止

#### Scenario: 指定子目錄且存在
- **WHEN** 使用者提供有效的 Git HTTPS URL 並指定 `subdir`（如 `services/api`），且該子目錄存在於 clone 後的儲存庫中
- **THEN** 系統以該子目錄作為專案根目錄繼續建置流程

#### Scenario: 指定子目錄但不存在
- **WHEN** 使用者指定的 `subdir` 在 clone 後的儲存庫中不存在
- **THEN** 系統 fallback 至儲存庫根目錄，並在建置日誌中輸出警告說明指定的子目錄不存在、實際使用根目錄

#### Scenario: subdir 格式不合法
- **WHEN** 使用者提供的 `subdir` 包含 `..`、`.`、開頭為 `/` 或其他特殊字元
- **THEN** 系統回傳錯誤訊息說明 subdir 格式不合法，建置流程中止

---

### Requirement: 接受本地路徑作為專案來源
系統 SHALL 接受使用者提供的本地絕對路徑，讀取該目錄內容，並在指定 `subdir` 時將工作目錄切換至該子目錄以供後續建置流程使用。

#### Scenario: 有效的本地路徑
- **WHEN** 使用者提供位於 `/tmp` 或 `/home/user` 下的有效目錄路徑
- **THEN** 系統使用該目錄作為專案來源，繼續建置流程

#### Scenario: 路徑不在白名單內
- **WHEN** 使用者提供的路徑不以 `/tmp` 或 `/home/user` 開頭
- **THEN** 系統拒絕請求，回傳錯誤訊息說明僅允許 `/tmp` 與 `/home/user` 下的路徑

#### Scenario: 路徑不存在
- **WHEN** 使用者提供的路徑在檔案系統上不存在
- **THEN** 系統回傳錯誤訊息說明路徑不存在，建置流程中止

#### Scenario: 路徑為檔案而非目錄
- **WHEN** 使用者提供的路徑指向一個檔案而非目錄
- **THEN** 系統回傳錯誤訊息說明路徑必須為目錄，建置流程中止

#### Scenario: 本地路徑指定子目錄且存在
- **WHEN** 使用者提供本地路徑並指定 `subdir`，且該子目錄存在
- **THEN** 系統以該子目錄作為專案根目錄繼續建置流程

#### Scenario: 本地路徑指定子目錄但不存在
- **WHEN** 使用者提供本地路徑並指定 `subdir`，但該子目錄不存在
- **THEN** 系統 fallback 至根目錄，並在建置日誌中輸出警告說明指定的子目錄不存在、實際使用根目錄
