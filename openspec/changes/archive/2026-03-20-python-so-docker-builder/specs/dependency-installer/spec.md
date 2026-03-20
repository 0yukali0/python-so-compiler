## ADDED Requirements

### Requirement: 自動偵測並選擇依賴安裝方式
系統 SHALL 在 builder container 內自動偵測專案使用的套件管理方式，並選擇對應的安裝指令安裝編譯期與執行期依賴。

#### Scenario: 偵測到 uv（pyproject.toml + uv.lock）
- **WHEN** 專案根目錄同時存在 `pyproject.toml` 與 `uv.lock`
- **THEN** 系統使用 `uv sync --no-dev --lock` 安裝依賴

#### Scenario: 偵測到 requirements.txt
- **WHEN** 專案根目錄存在 `requirements.txt`，但未偵測到 `uv.lock`
- **THEN** 系統使用 `pip install -r requirements.txt` 安裝依賴

#### Scenario: 同時存在 uv.lock 與 requirements.txt 時優先使用 uv
- **WHEN** 專案根目錄同時存在 `uv.lock` 與 `requirements.txt`
- **THEN** 系統優先選擇 `uv sync --no-dev --lock`，忽略 `requirements.txt`

#### Scenario: 無法偵測到任何依賴設定
- **WHEN** 專案根目錄既無 `uv.lock` 也無 `requirements.txt`
- **THEN** 系統在建置日誌中提示找不到依賴設定，跳過依賴安裝步驟，繼續建置流程

#### Scenario: 依賴安裝失敗
- **WHEN** `uv sync` 或 `pip install` 執行過程中發生錯誤
- **THEN** 系統串流完整錯誤輸出，建置流程中止
