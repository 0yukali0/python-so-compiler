## ADDED Requirements

### Requirement: 使用專案 Dockerfile 建置最終 image
系統 SHALL 以專案根目錄下的 `Dockerfile` 為基礎，將編譯後的專案目錄作為 build context，建置最終 Docker image。

#### Scenario: 成功建置最終 image
- **WHEN** 專案根目錄存在 `Dockerfile`，且編譯步驟已完成
- **THEN** 系統執行 `docker build` 以編譯後的專案目錄為 context，成功建置最終 image

#### Scenario: Dockerfile 不存在
- **WHEN** 專案根目錄不存在 `Dockerfile`
- **THEN** 系統回傳錯誤訊息說明 `Dockerfile` 為必要，建置流程中止

#### Scenario: docker build 執行失敗
- **WHEN** `docker build` 過程發生錯誤
- **THEN** 系統串流完整 Docker build 日誌，建置流程中止

---

### Requirement: 支援使用者自訂 image 名稱與 tag
系統 SHALL 允許使用者指定輸出 Docker image 的名稱（name）與版本標籤（tag），並以此為最終 image 命名。

#### Scenario: 使用者指定名稱與 tag
- **WHEN** 使用者提供 image 名稱（如 `my-app`）與 tag（如 `v1.0.0`）
- **THEN** 系統以 `docker build -t my-app:v1.0.0` 建置 image

#### Scenario: 使用者未指定 tag
- **WHEN** 使用者提供 image 名稱但未指定 tag
- **THEN** 系統使用 `latest` 作為預設 tag

#### Scenario: 使用者未指定名稱
- **WHEN** 使用者未提供 image 名稱
- **THEN** 系統回傳錯誤訊息說明 image 名稱為必填欄位，建置流程中止
