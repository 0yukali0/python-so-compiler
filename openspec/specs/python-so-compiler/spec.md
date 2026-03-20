## ADDED Requirements

### Requirement: 在 builder container 內將 .py 編譯為 .so
系統 SHALL 動態建置一個 builder Docker image（含 GCC、CPython、Cython），並在其中將專案的 `.py` 檔編譯為 `.so` 二進位擴充模組。

#### Scenario: 成功編譯所有 Python 檔
- **WHEN** 專案來源中存在 `.py` 檔且 `.ignorepy` 正確配置
- **THEN** 系統在 builder container 內編譯所有未被排除的 `.py` 為 `.so`，產出不含被編譯 `.py` 原始碼的編譯目錄

#### Scenario: builder image 建置失敗
- **WHEN** builder Docker image 建置過程發生錯誤
- **THEN** 系統回傳錯誤訊息並串流相關日誌，建置流程中止

#### Scenario: Cython 編譯特定檔案失敗
- **WHEN** 某個 `.py` 檔在 Cython 編譯過程中產生錯誤
- **THEN** 系統串流完整編譯錯誤訊息，建置流程中止

---

### Requirement: 遵守 .ignorepy 排除清單
系統 SHALL 讀取專案根目錄下的 `.ignorepy` 檔案，將符合規則的 `.py` 檔直接複製至輸出目錄而不進行編譯；若 `.ignorepy` 不存在則回傳錯誤，建置流程中止。

#### Scenario: .ignorepy 排除特定檔案
- **WHEN** 專案根目錄存在 `.ignorepy`，其中列出 `config.py`
- **THEN** `config.py` 直接複製至輸出目錄，保留原始 Python 原始碼，不編譯為 `.so`

#### Scenario: .ignorepy 使用 glob pattern
- **WHEN** `.ignorepy` 中包含 `scripts/*.py` 這樣的 glob pattern
- **THEN** 所有符合該 pattern 的檔案直接複製，不編譯

#### Scenario: .ignorepy 不存在
- **WHEN** 專案根目錄沒有 `.ignorepy` 檔案
- **THEN** 系統回傳錯誤訊息說明 `.ignorepy` 檔案為必要，建置流程中止

#### Scenario: .ignorepy 中的空行與註解
- **WHEN** `.ignorepy` 中包含空行或 `#` 開頭的行
- **THEN** 系統忽略這些行，不影響其他規則的套用

---

### Requirement: 偵測 Python 版本用於 builder image
系統 SHALL 自動偵測目標專案所需的 Python 版本，以確保 builder image 使用一致的 Python 版本進行編譯。

#### Scenario: 從 pyproject.toml 偵測版本
- **WHEN** 專案根目錄存在 `pyproject.toml` 且其中指定了 Python 版本
- **THEN** 系統使用該版本作為 builder image 的 Python 版本

#### Scenario: 從 .python-version 偵測版本
- **WHEN** 專案根目錄存在 `.python-version` 檔案
- **THEN** 系統讀取其內容作為 Python 版本

#### Scenario: 無法偵測版本
- **WHEN** 專案中找不到任何版本標示檔案
- **THEN** 系統使用預設版本 `3.11`，並在建置日誌中提示使用者
