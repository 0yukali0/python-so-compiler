## ADDED Requirements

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

---

### Requirement: 即時建置日誌顯示
系統 SHALL 透過 SSE 接收後端串流的建置日誌，並即時顯示於介面上。

#### Scenario: 建置進行中顯示日誌
- **WHEN** 建置任務執行中
- **THEN** 前端即時顯示每一行建置日誌，新日誌自動捲動至底部

#### Scenario: 建置成功
- **WHEN** 後端回報建置完成
- **THEN** 前端顯示成功狀態訊息

#### Scenario: 建置失敗
- **WHEN** 後端回報建置失敗
- **THEN** 前端顯示失敗狀態訊息，並保留完整錯誤日誌供使用者檢視

#### Scenario: 連線中斷
- **WHEN** SSE 連線意外中斷
- **THEN** 前端顯示連線中斷提示，並提供重新連線按鈕
