## MODIFIED Requirements

### Requirement: CLI 工具支援完整建置流程
系統 SHALL 提供以 Click 實作的 CLI 工具，允許使用者透過指令列執行完整的編譯與 Docker image 打包流程，直接呼叫服務層函式，不依賴後端服務是否啟動。支援透過 `--subdir` 指定專案子目錄。

#### Scenario: 使用 Git URL 執行建置
- **WHEN** 使用者執行 `pysobuilder build --source https://github.com/... --image-name my-app --tag v1.0`
- **THEN** CLI 執行完整建置流程，即時輸出建置日誌至終端機，完成後顯示成功訊息

#### Scenario: 使用本地路徑執行建置
- **WHEN** 使用者執行 `pysobuilder build --source /home/user/my-project --image-name my-app`
- **THEN** CLI 使用指定的本地目錄執行完整建置流程

#### Scenario: 指定 Git ref
- **WHEN** 使用者執行 `pysobuilder build --source https://... --ref v2.0.0 --image-name my-app`
- **THEN** CLI clone 指定 ref 的儲存庫並執行建置

#### Scenario: 指定子目錄
- **WHEN** 使用者執行 `pysobuilder build --source https://... --subdir services/api --image-name my-app`
- **THEN** CLI 將 `subdir` 傳遞給 pipeline，以指定子目錄作為專案根目錄執行建置

#### Scenario: 未指定 image 名稱
- **WHEN** 使用者執行 `pysobuilder build --source https://...` 但未提供 `--image-name`
- **THEN** CLI 顯示錯誤訊息說明 `--image-name` 為必填參數，並顯示使用說明

#### Scenario: tag 預設為 latest
- **WHEN** 使用者執行建置指令但未指定 `--tag`
- **THEN** CLI 使用 `latest` 作為預設 tag

#### Scenario: 本地路徑不在白名單
- **WHEN** 使用者提供的本地路徑不在 `/tmp` 或 `/home/user` 下
- **THEN** CLI 顯示錯誤訊息說明路徑限制，建置流程中止

#### Scenario: 顯示說明
- **WHEN** 使用者執行 `pysobuilder --help` 或 `pysobuilder build --help`
- **THEN** CLI 顯示完整的指令說明與所有可用參數，包含 `--subdir`
