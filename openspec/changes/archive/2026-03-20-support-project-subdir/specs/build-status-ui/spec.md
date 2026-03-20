## MODIFIED Requirements

### Requirement: 建置提交表單
系統 SHALL 提供 React 網頁介面，讓使用者填寫建置所需的所有參數並提交建置任務，包含選填的子目錄欄位。

#### Scenario: 填寫 Git URL 並提交
- **WHEN** 使用者在表單中輸入有效的 Git HTTPS URL、可選的 ref（branch/tag/commit）、image 名稱與 tag，並點擊提交
- **THEN** 系統向後端發送建置請求，並跳轉至建置進度頁面

#### Scenario: 填寫本地路徑並提交
- **WHEN** 使用者選擇本地路徑模式，輸入有效路徑、image 名稱與 tag，並點擊提交
- **THEN** 系統向後端發送建置請求，並跳轉至建置進度頁面

#### Scenario: 指定子目錄
- **WHEN** 使用者在「子目錄」欄位填入路徑（如 `services/api`）並提交
- **THEN** 系統將 `subdir` 包含在建置請求中送出

#### Scenario: 子目錄欄位留空
- **WHEN** 使用者未填寫子目錄欄位
- **THEN** 系統以根目錄作為專案來源，不傳遞 subdir 參數

#### Scenario: 必填欄位為空時提交
- **WHEN** 使用者未填寫 image 名稱或未提供任何來源（URL 或路徑）即點擊提交
- **THEN** 系統在表單上顯示驗證錯誤訊息，不發送請求
