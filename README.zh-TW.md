<h1 align="center">TypeScript 中 void 型別用法的型別感知靜態分析</h1>

<p align="center"><strong>設計、實作與實證評估</strong></p>

<p align="center">
  Samson Liu<br>
  技術報告 TR-VOID-13433 · 版本 1.2.0 · 2026 年 12 月 25 日<br>
  獨立研究
</p>

<p align="center">
  <a href="#technical-report">技術報告</a> |
  <a href="report/technical-report.zh-TW.pdf">PDF</a> |
  <a href="https://github.com/samsonliu11/typescript-eslint/tree/feat/advanced-void-analysis/packages/eslint-plugin/src">實作</a> |
  <a href="#datasets">資料集</a> |
  <a href="#evaluation">實驗評估</a> |
  <a href="#reproduction">重現</a> |
  <a href="#downloads">下載</a> |
  <a href="#citation">引用</a>
</p>

<p align="center">
  <a href="README.md">English</a> |
  <a href="README.zh-CN.md">简体中文</a> |
  繁體中文
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-blue"></a>
  <a href="https://github.com/samsonliu11/typescript-void-static-analysis/releases/tag/v1.2.0"><img alt="Release: v1.2.0" src="https://img.shields.io/badge/Release-v1.2.0-blue"></a>
  <a href="REPRODUCIBILITY.md"><img alt="Reproducibility: documented" src="https://img.shields.io/badge/Reproducibility-documented-blue"></a>
</p>

---

<a id="overview"></a>

## 概述

本儲存庫包含一份關於 TypeScript 中 `void` 的型別感知靜態分析的技術報告，以及該報告所依據的資料集、指令稿、原始結果和證據。

**問題。** `void` 作為回傳型別時有意義，在其他位置上則很少有意義。typescript-eslint 的規則 [`no-invalid-void-type`](https://typescript-eslint.io/rules/no-invalid-void-type/) 報告其他用法。對於 `Container<void>` 這樣的型別引數，答案取決於 `Container` 的宣告如何使用其型別參數。

**現有行為。** 已發布的規則僅依據語法判定型別引數，並不讀取該宣告。在下面的程式中，它的三個判定有兩個是錯誤的：

```ts
type Container<T> = { value: T }; // T 是所儲存資料的型別
type Callback<T> = () => T; // T 是回傳型別
declare function create<T>(): T; // T 是回傳型別

type A = Container<void>; // 已發布的規則：接受    型別感知規則：報告
type B = Callback<void>; //  已發布的規則：接受    型別感知規則：接受
create<void>(); //           已發布的規則：報告    型別感知規則：接受
```

**研究動機。** typescript-eslint 的議題 [#8113](https://github.com/typescript-eslint/typescript-eslint/issues/8113) 提議改用型別資訊。拉取請求 [#13433](https://github.com/typescript-eslint/typescript-eslint/pull/13433) 實作了該提議。

**範圍。** 本報告描述該演算法，並評估其正確性、代價和尚存的缺陷。報告涉及一條程式碼檢查規則，並依據由該議題導出的參考語意對其進行評判。所得結果描述的是所考察的程式，不能推廣到一般的 TypeScript 程式碼。

> [!IMPORTANT]
> 在最後一次檢視時（2026-12-25T08:54:56Z），拉取請求 #13433 **處於開啟狀態，正在審查，尚未合併**。本報告是獨立報告，不是 typescript-eslint 專案的出版物，也沒有維護者接受該設計。

<a id="technical-report"></a>

## 技術報告

| | |
| --- | --- |
| 標題 | TypeScript 中 void 型別用法的型別感知靜態分析：設計、實作與實證評估 |
| 作者 | Samson Liu（[@samsonliu11](https://github.com/samsonliu11)） |
| 編號 | TR-VOID-13433 |
| 版本 | 1.2.0，2026 年 12 月 25 日（[變更記錄](CHANGELOG.md)） |
| 英文版 | [PDF](report/technical-report.pdf)（120 頁）· [線上版](report/technical-report.md) |
| 簡體中文版 | [PDF](report/technical-report.zh-CN.pdf)（120 頁）· [線上版](report/technical-report.zh-CN.md) |
| 繁體中文版 | [PDF](report/technical-report.zh-TW.pdf)（122 頁）· [線上版](report/technical-report.zh-TW.md) |
| 範圍 | 已發布的規則、提議、實作、對實作的評估及其尚存的缺陷 |
| 發表狀態 | 獨立技術報告，未經同行審查；發布版本為 [v1.2.0](https://github.com/samsonliu11/typescript-void-static-analysis/releases/tag/v1.2.0) |

以英文版為準。兩個中文版是完整譯本，其章節、表格、插圖和數值均與英文版相同。

<a id="research-questions"></a>

## 研究問題

編號與報告一致（[第 1.3 節](report/technical-report.zh-TW.md#sec-rqs)）。

| | 問題 | 報告章節 |
| --- | --- | --- |
| RQ1 | 原有規則如何工作？ | [2.5](report/technical-report.zh-TW.md#sec-baseline) |
| RQ2 | 為什麼語法層面的判定不足以處理型別引數？ | [2.5.3](report/technical-report.zh-TW.md#sec-baseline-limits)、[8.1](report/technical-report.zh-TW.md#sec-suite-results) |
| RQ3 | TypeScript 的哪些變化塑造了這一問題？ | [2.1](report/technical-report.zh-TW.md#sec-ts-types) 至 [2.3](report/technical-report.zh-TW.md#sec-generic-params) |
| RQ4 | 早期貢獻者報告了哪些問題，又提出了哪些方案？ | [2.6.1](report/technical-report.zh-TW.md#sec-history-issues) |
| RQ5 | #8113 提出了哪些要求？ | [2.6.2](report/technical-report.zh-TW.md#sec-history-8113)、[13.2](report/technical-report.zh-TW.md#sec-objectives) |
| RQ6 | 相對於上游基線，#13433 引入了什麼？ | [6.1](report/technical-report.zh-TW.md#sec-architecture)、[6.5](report/technical-report.zh-TW.md#sec-milestones) |
| RQ7 | 該分析如何作出判定，其漸近代價是多少？ | [5](report/technical-report.zh-TW.md#sec-approach) |
| RQ8 | 哪些改進可以測量，幅度有多大？ | [8.1](report/technical-report.zh-TW.md#sec-suite-results)、[8.2](report/technical-report.zh-TW.md#sec-realworld)、[8.4](report/technical-report.zh-TW.md#sec-adversarial)、[8.7](report/technical-report.zh-TW.md#sec-variants-results) |
| RQ9 | 該分析的時間與記憶體代價是多少？ | [8.5](report/technical-report.zh-TW.md#sec-experiments)、[8.6](report/technical-report.zh-TW.md#sec-exp-memory)、[9.4](report/technical-report.zh-TW.md#sec-computational-cost) |
| RQ10 | 它在哪些地方是錯誤或不完整的，可以如何修正？ | [10](report/technical-report.zh-TW.md#sec-errors)、[12](report/technical-report.zh-TW.md#sec-limitations) |

<a id="approach"></a>

## 分析方法

對於每個 `void` 型別引數，該分析找出接收它的型別參數，並判定該型別參數如何被使用。若未找到有意義的使用，則報告該 `void`。

![v2.0.0 中該實作的模組](figures/generated/zh-TW/fig02-proposed-architecture.png)

- **型別參數的使用。** 若某處使用賦予 `void` 意義，則該使用是有意義的：回傳型別、陣列或元組的元素、函式的最後一個必要參數，或 `this` 參數（[第 4.3 節](report/technical-report.zh-TW.md#sec-reference)）。
- **宣告分析。** 型別參數的使用從其所有者的各處宣告中收集。首先讀取寫出的型別；只有當寫出的型別不足以得出結論時，才解析由編譯器推論的型別（[第 5.2 節](report/technical-report.zh-TW.md#sec-arch-uses)）。
- **型別參數傳播。** 若型別參數被繼續傳遞給另一個宣告，如 `type Handler<T> = Box<T>`，則依據接收它的型別參數的使用進行判定（[第 5.3 節](report/technical-report.zh-TW.md#sec-propagation)）。
- **圖表示。** 型別參數為節點，繼續傳遞為有向邊。若能到達一個具有有意義使用的節點，則接受該 `void`（[第 5.4 節](report/technical-report.zh-TW.md#sec-graph)）。
- **環的處理。** 遞迴宣告會產生環。搜尋對每個型別參數至多走訪一次（[第 5.6 節](report/technical-report.zh-TW.md#sec-search)）。
- **遞迴型別。** 推論型別的走訪使用佇列，以及由型別與位置的二元組構成的已走訪集合。受審查版本使用遞迴，且已走訪集合只包含型別（[第 5.5 節](report/technical-report.zh-TW.md#sec-uses-inferred)）。
- **記憶化。** 使用情況和判定結果在一個 TypeScript 程式的生命週期內快取，因此共用宣告的檔案也共用這些結果（[第 5.7 節](report/technical-report.zh-TW.md#sec-caches)）。
- **分析預算與終止性。** 搜尋對每個宣告至多展開 50 個型別。所提交的候選版本 `cbd1deb0a` 對類別的每個成員分別計數，並為整個類別增加 5,000 個不同型別的上限。因此，對於無限展開的型別，搜尋也能終止；達到上限時接受該 `void`（[第 5.8 節](report/technical-report.zh-TW.md#sec-termination)）。
- **編譯器整合。** 該分析使用公開的 TypeScript 編譯器 API 和 typescript-eslint 的解析器服務。沒有型別資訊時，該規則不檢查型別引數（[第 6.2 節](report/technical-report.zh-TW.md#sec-compiler-api)和[第 6.4 節](report/technical-report.zh-TW.md#sec-arch-rule)）。

設有 $n$ 個型別參數、$m$ 條邊和 $q$ 個待判定的型別引數，則所有搜尋總共需要 $O(q(n+m))$ 步（[第 5.8.3 節](report/technical-report.zh-TW.md#sec-complexity)）。

<a id="evaluation"></a>

## 實驗評估

各建置版本以其提交識別。不同建置版本的結果從不合併。

| 建置版本 | 提交 | 狀態 |
| --- | --- | --- |
| 基線 | `05c212380` | 已發布的上游規則 |
| v2.0.0 | `7e62194e0` | 受審查版本 |
| `bd0fe74d3` | `bd0fe74d3` | 審查之後的修正；已在拉取請求中公開，未經審查 |
| `fc90becff` | `fc90becff` | 拉取請求中較早的提交，未經審查 |
| `cbd1deb0a`：依成員上限 | `cbd1deb0a`，以原始碼樹相同的本地提交 `a30589dd9` 測量 | **所提交的候選版本**，拉取請求的最新提交，未經審查 |
| 三個本地變體：共用上限、選擇性上限、選擇性依成員上限 | `fc90becff` 之上的本地提交 | 研究變體；未公開，且不屬於該拉取請求 |

### 人工建構案例集

共 97 個案例，分為 11 個分類，其中 93 個可由參考語意判定，4 個有歧義（[第 8.1 節](report/technical-report.zh-TW.md#sec-suite-results)）。

| 建置版本 | TP | FP | TN | FN | 未執行 | 精確率 | 召回率 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 基線 | 13 | 11 | 37 | 27 | 5 | 0.542 | 0.325 |
| v2.0.0 | 33 | 0 | 52 | 8 | 0 | 1.000 | 0.805 |
| `bd0fe74d3` | 34 | 0 | 52 | 7 | 0 | 1.000 | 0.829 |
| `fc90becff` | 34 | 0 | 52 | 7 | 0 | 1.000 | 0.829 |
| 四個上限變體 | 34 | 0 | 52 | 7 | 0 | 1.000 | 0.829 |

### 真實程式碼評估

223 個檔案中的 1,377 處 `void` 型別引數與預設值，其中 3 處有歧義（[第 8.2 節](report/technical-report.zh-TW.md#sec-realworld)）。

| 建置版本 | TP | FP | TN | FN | 精確率 | 召回率 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 基線 | 0 | 0 | 1,316 | 58 | 不適用 | 0.000 |
| v2.0.0 及所有更晚的建置版本 | 58 | 0 | 1,316 | 0 | 1.000 | 1.000 |

這 1,377 處中沒有任何一處觸及審查之後所修正的程式碼。更晚的建置版本結果相同，這是沒有出現迴歸的證據，而不是改進的證據。

![各建置版本在人工建構案例集和真實程式碼上的結果](figures/generated/zh-TW/fig08-diagnostic-behavior.png)

### 迴歸測試

在 `fc90becff` 處，兩條規則的測試在三種解析器後端上均通過：經典的 TypeScript 後端通過 458 個，tsgo 和 tsrs 各通過 454 個、跳過 4 個（[第 8.3 節](report/technical-report.zh-TW.md#sec-regression)）。取自該規則自身測試的 574 個檢查單元，在 v2.0.0 和所有更晚的建置版本上得到相同的報告。

### 對抗性案例

下表列出在為使分析失敗而撰寫的程式上的錯誤判定（[第 8.4 節](report/technical-report.zh-TW.md#sec-adversarial)）。*未結束*表示分析使堆疊溢位或耗盡了堆積。

| 程式 | v2.0.0 | `bd0fe74d3` | `fc90becff` | 共用上限 | 選擇性上限 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 由審查得出的 15 個案例 | 7 | 0 | 0 | 0 | 0 |
| 針對修正的 12 個探測案例 | 9 | 6 | 2 | 1 | 1 |
| 36 個類別欄位 | 25 誤報 | 24 誤報 | 0 | 0 | 0 |
| 17 個有限推論型別 | 0 | 10 漏報 | 10 漏報 | 3 漏報 | 1 漏報 |
| 10 個無限推論型別 | 10 未結束 | 0 | 0 | 0 | 0 |
| 8 個含有大量欄位的類別 | 0 | 0 | 2 漏報 | 0 | 0 |

v2.0.0 在審查案例上的七次失敗中，六次是錯誤判定，第七次是該程式碼檢查規則在一個編譯器能夠接受的程式上發生的堆疊溢位。編譯器自身溢位的程式單獨記錄（[第 10.5 節](report/technical-report.zh-TW.md#sec-errors-compiler)）。

### 效能評估

該規則冷檢查時間的中位數，於 2026-12-20 在 Intel Core i9-9880H 上測得，涵蓋截至 v2.0.0 的建置版本（[第 8.5 節](report/technical-report.zh-TW.md#sec-experiments)）。

| 程式 | 基線 | v2.0.0 |
| --- | ---: | ---: |
| 不含 `void` 型別引數 | 75.2 ms | 74.8 ms |
| 1,000 次帶有 `void` 型別引數的呼叫 | 32.4 ms | 66.7 ms |
| 300 個推論的回傳型別，17 個合成情境中額外負擔最大 | 41.9 ms | 160.1 ms |
| typescript-eslint 的 248 個原始檔 | 381.6 ms | 380.8 ms |

依程式快取（v1.3.0）使 80 個共用宣告的檔案的冷檢查時間由 439.5 ms 降至 86.1 ms。這些實驗沒有測量 `bd0fe74d3` 和 `fc90becff` 的效能。另一次執行對更晚的建置版本進行了相互比較（[第 8.7.3 節](report/technical-report.zh-TW.md#sec-later-cost)）。

### 資源消耗

在配置記憶體最多的情境中，冷檢查在 v1.2.0 處配置 57.0 MB，自 v1.3.0 起為 22.8 MB。在 9 次測量中的 8 次，快取沒有使 TypeScript 程式在最後一次使用之後繼續存活；那一次例外在重複測量中沒有再次出現（[第 8.6 節](report/technical-report.zh-TW.md#sec-exp-memory)）。

### 對抗性程式上的代價

這些程式是為使搜尋承受壓力而撰寫的，不能說明一般程式碼的情形。在最大的樞紐圖（1,600 個型別參數）上，冷檢查在 v2.0.0 處為 745.1 ms，在基線處為 127.4 ms，且時間呈二次成長（[第 8.5.5 節](report/technical-report.zh-TW.md#sec-exp-f)）。

更晚的建置版本在推論型別上進行了比較（[第 8.7.3 節](report/technical-report.zh-TW.md#sec-later-cost)）。對於無限展開的型別，共用上限的時間最多為 `bd0fe74d3` 的 9.9 倍，堆積成長量最多為 12.3 倍；選擇性上限的時間為其 0.49 至 1.71 倍，依成員上限為 0.43 至 1.22 倍。這些程式沒有顯示選擇性上限的最壞情形。它對類別的每個推論成員和每個宣告分別計數，沒有任何上限涵蓋整個類別；因此，若一個類別有許多成員，且其型別來自許多宣告，工作量就會成倍增加。

含有大量成員的類別顯示了這一點（[第 8.7.4 節](report/technical-report.zh-TW.md#sec-many-members)）。對一個有 100 個欄位、每個欄位的型別來自 100 個宣告的類別進行一次檢查，其代價如下（在閒置的機器上五次執行的中位數；堆積成長量為 512 MB 半空間下三次執行的中位數）：

| | `bd0fe74d3` | `fc90becff` | 共用上限 | 選擇性上限 | 依成員上限 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 處理器指令數（十億） | 1.8 | 3.0 | 2.4 | 30.4 | 2.6 |
| 檢查器建立的型別數 | 1 | 12,346 | 4,206 | 615,946 | 7,690 |
| 耗時（s） | 0.01 | 0.13 | 0.10 | 2.3 | 0.09 |
| 堆積成長量（MB） | 5 | 43 | 21 | 790 | 26 |
| 無效的 `void` | 已報告 | 漏報 | 漏報 | 已報告 | 漏報 |

這些數值不能與上文的時間比較；指令數包括載入該規則。時間在很大程度上取決於機器的負載：選擇性上限較早在負載下的單次執行耗時 6.7 s；若以 100 個方法代替欄位，則為 10.0 s（在閒置的機器上為 2.7 s）。`bd0fe74d3` 能發現無效的 `void`，是因為它不檢視欄位；出於同樣的原因，它會錯誤地報告有效的類別。依成員上限以涵蓋整個類別的第二個上限避免了選擇性上限的代價，但它漏掉無效的 `void`，漏掉 `fc90becff` 能夠報告的某些含有超過 5,000 個型別的類別，並且在許多成員具有同一型別時不限制時間。沒有任何變體在每個方面都優於 `fc90becff`。在所檢查的原始碼中，沒有任何類別接近這些上限中的任何一個。依成員上限已作為 `cbd1deb0a` 公開；其餘變體均未公開。

在提交之前，又在 712 個程式上將依成員上限與 `fc90becff` 作了一次比較。它修正了 145 個漏報，並遺失九個報告，後者均出現在需要超過 5,000 個不同型別的類別中。在參考語意能夠判定的 677 個程式上，兩個建置版本都沒有誤報。在真實程式碼中的 1,377 處用法上沒有任何變化，因為其中沒有一處觸及有差異的程式碼。

<a id="requirements"></a>

## 環境要求

| 用途 | 要求 |
| --- | --- |
| 檢查檔案與報告中的數值 | Python 3.9 或更高版本，僅需標準程式庫 |
| 重複實驗 | Node.js 25.9.0，或支援 `--experimental-strip-types` 的其他版本；pnpm；Git；Bash；Python 3（使用的是 3.12.9） |
| 編譯器與程式碼檢查工具 | TypeScript 6.0.3、ESLint 10.16.0 和 `@typescript-eslint/parser` 8.76.0，隨下述簽出目錄一併安裝；部分較晚的執行使用 ESLint 10.17.0 和解析器 8.77.0 |
| 建置各 PDF 版本 | TeX Live；中文版還需要 XeTeX 和 Noto CJK 字體（[BUILD.md](BUILD.md)） |
| 作業系統 | 所有已記錄的結果均在 macOS 14.2.1 上得出；未在 Linux 或 Windows 上嘗試過這些指令稿 |
| 硬體 | Intel Core i9-9880H，16 GB 記憶體 |
| 磁碟空間 | 約 2 GB，其中簽出目錄 1.1 GB，各建置版本 0.1 GB |

[附錄 B](report/technical-report.zh-TW.md#app-dependencies) 列出所有版本。

<a id="setup"></a>

## 環境設定

複製（clone）本儲存庫。若只檢查已記錄的結果，這一步已足夠：

```bash
git clone https://github.com/samsonliu11/typescript-void-static-analysis.git
cd typescript-void-static-analysis
```

實驗還需要簽出作者的 [typescript-eslint 衍生儲存庫](https://github.com/samsonliu11/typescript-eslint)，其中包含所研究的各個提交。真實程式碼語料就是該簽出目錄中的原始檔和已安裝的套件，因此必須恰好簽出以下提交：

```bash
git clone https://github.com/samsonliu11/typescript-eslint.git ../typescript-eslint
cd ../typescript-eslint
git checkout --detach 7e62194e0f5b3c62c510092b26286acbb96424b5
pnpm install && pnpm run build
cd ../typescript-void-static-analysis
```

設定環境。這些命令針對 Bash 撰寫；zsh 不會把 `$RUN` 拆分為多個詞。指令稿只讀取該簽出目錄，從不寫入；規則的各建置版本寫入 `VOID_WORK`：

```bash
export TSESLINT_REPO=$(cd ../typescript-eslint && pwd)
export VOID_WORK=$(mktemp -d)
export S=experiments/scripts
export RUN="node --no-warnings --experimental-strip-types"
```

準備各實作版本，它們從該簽出目錄的相應提交中提取：

```bash
$S/build-variants.sh
```

驗證安裝。該命令輸出一個範例檔案中每個型別參數的使用情況；前三行屬於圖 4 和圖 6 的範例：

```bash
$RUN $S/explain-uses.mts v2.0.0 experiments/datasets/explain-figure-examples.ts
```

```text
R of Result                  meaningful=false this=false passedTo=[T of Handler, V of Chain]
T of Handler                 meaningful=false this=false passedTo=[U of Box]
U of Box                     meaningful=true this=false passedTo=[]
```

<a id="usage"></a>

## 使用方法

**輸入。** `explain-uses.mts` 接受一個建置版本和一個 TypeScript 檔案，並輸出該檔案中每個型別參數的使用情況。可選的第三個參數把輸出限制在給定的宣告上：

```bash
$RUN $S/explain-uses.mts fc90becff path/to/file.ts Container,Callback
```

**執行。** 評估指令稿接受以逗號分隔的建置版本列表，並寫入一個 JSON 檔案或目錄：

```bash
$RUN $S/correctness.mts results/raw/correctness baseline,v2.0.0
$RUN $S/realworld.mts libs baseline,v2.0.0 results/raw/realworld/libs.json
```

**輸出。** 原始結果寫入 `results/raw`。由此產生的 Markdown 和 JSON 摘要位於 `results/summaries`，CSV 表格位於 `results/processed`。每個原始檔案都記錄 Node.js、TypeScript、ESLint 和解析器的版本。

**設定。**

| 名稱 | 分類 | 含義 |
| --- | --- | --- |
| `TSESLINT_REPO` | 環境變數 | typescript-eslint 的簽出目錄，只讀取 |
| `VOID_WORK` | 環境變數 | 存放規則各建置版本的目錄 |
| `VOID_BUDGET` | 環境變數 | 建置版本 `bd0fe74d3-budget` 的預算；預設為 50 |
| `<variants>` | 參數 | 由 `build-variants.sh` 產生的建置版本，例如 `baseline,v2.0.0,fc90becff` |
| `<corpus>` | `realworld.mts` 的參數 | `sources`、`libs`、`packages` 或 `tests` |
| `<suite>` | `run-benchmarks.sh` 的參數 | `synthetic`、`syntax`、`depth`、`graph`、`shared`、`files`、`options`、`realistic`、`coldstart` 或 `memory`；預設為全部 |

[附錄 B.4](report/technical-report.zh-TW.md#tab-options) 描述該程式碼檢查規則自身的選項。

<a id="reproduction"></a>

## 重現實驗

### 快速驗證

以下命令依據總和檢查碼檢查每個檔案，並由原始結果重新計算報告中的數值。它們只需要 Python 3.9 或更高版本，用時不到一分鐘：

```bash
shasum -a 256 -c SHA256SUMS --quiet
python3 scripts/check-repository.py
```

### 完整重現

下列實驗使用[環境設定](#setup)中的環境。它們會覆寫 `results/` 中已記錄的檔案，因此應在本儲存庫的副本中執行。EXP-1 至 EXP-10 是確定性的：每次執行都給出相同的判定。

| 實驗 | RQ | 資料集 | 建置版本 | 預期結果 | 報告章節 | 執行時間 |
| --- | --- | --- | --- | --- | --- | ---: |
| EXP-1 人工建構案例集 | RQ2、RQ8 | 97 個案例 | `$ALL`、`$NEXT` | 表 13 和表 14 | [8.1](report/technical-report.zh-TW.md#sec-suite-results) | 4 min 41 s |
| EXP-2 真實程式碼 | RQ8 | `libs`、`packages`、`sources` | `$NEXT` | 58 處中報告 58 處，無誤報（表 15） | [8.2](report/technical-report.zh-TW.md#sec-realworld) | 18 min 15 s |
| EXP-3 該規則自身的測試 | RQ8 | `tests`，574 個檢查單元 | `$NEXT` | v2.0.0 與更晚的建置版本之間沒有差異 | [8.3.1](report/technical-report.zh-TW.md#sec-tests-corpus) | 18 min 42 s |
| EXP-4 審查案例 | RQ8、RQ10 | 15 個案例 | `tsc`、`$NEXT` | v2.0.0：7 個錯誤；更晚的建置版本：0 個（表 22） | [8.4.1](report/technical-report.zh-TW.md#sec-review) | 25 min 9 s |
| EXP-5 探測案例 | RQ10 | 12 個探測案例 | `$NEXT` | 錯誤數為 9、6 和 2（表 22） | [8.4.2](report/technical-report.zh-TW.md#sec-probes) | 49 s |
| EXP-6 欄位與推論型別 | RQ10 | 71 個程式 | `$NEXT` | 表 22 | [8.4.3](report/technical-report.zh-TW.md#sec-later-results) | 6 min 58 s |
| EXP-7 元組其餘參數的形式（D1） | RQ10 | 18 種形式 | `$NEXT` | 與 v2.0.0 相同 | [10.2.1](report/technical-report.zh-TW.md#sec-d1) | 30 s |
| EXP-8 省略的參數（D3） | RQ10 | [`void-omission`](experiments/datasets/void-omission) | 三種編譯器 | 在泛型呼叫處不能省略 | [10.2.3](report/technical-report.zh-TW.md#sec-d3) | 14 s |
| EXP-9 界限的設計 | RQ8、RQ10 | 14 個程式 | 四個提交 | 表 24 | [8.7.2](report/technical-report.zh-TW.md#sec-budget-results) | 10 s |
| EXP-10 原型修正 | RQ10 | 針對 D1 至 D3 的修補檔 | 加修補檔的 v2.0.0 | 三者並用時召回率為 0.951；按設計有 11 個現有測試失敗 | [10.2.4](report/technical-report.zh-TW.md#sec-combined) | 10 min 32 s |
| EXP-11 解析器後端（實驗 J） | RQ8 | 兩條規則的測試 | `fc90becff` | 通過 458、454 和 454 個 | [8.3.2](report/technical-report.zh-TW.md#sec-exp-backends) | 1 min 41 s |
| EXP-12 效能與記憶體（實驗 A 至 I、K） | RQ9 | 合成情境，248 個原始檔 | 截至 v2.0.0 | 表 38 至表 42；時間取決於機器 | [8.5](report/technical-report.zh-TW.md#sec-experiments)、[8.6](report/technical-report.zh-TW.md#sec-exp-memory) | 2 h 51 min |
| EXP-13 更晚的建置版本的代價 | RQ9 | 14 個程式 | `bd0fe74d3` 及更晚的建置版本 | 表 25；時間取決於機器 | [8.7.3](report/technical-report.zh-TW.md#sec-later-cost) | 閒置的機器上 1 min 21 s |
| EXP-14 含有大量成員的類別 | RQ9、RQ10 | 129 個程式，1,200 個隨機類別 | `bd0fe74d3` 及更晚的建置版本 | 表 26 至表 28；判定和型別數是確定性的，時間取決於機器 | [8.7.4](report/technical-report.zh-TW.md#sec-many-members) | 閒置的機器上 5 min 15 s |

執行時間來自在同時承擔其他負載的機器上進行的驗證執行；空閒的機器所需時間更短。`$NEXT` 的執行時間包含共用上限和選擇性上限這兩個建置版本，EXP-13 的執行時間包含全部四個上限變體；EXP-14 只以已公開的建置版本計時。依成員上限可以作為 `cbd1deb0a` 建置。另外三個本地建置版本的原始碼未公開，因此無法重複建置（[第 11.4 節](report/technical-report.zh-TW.md#sec-threats-reproducibility)）。[REPRODUCIBILITY.md](REPRODUCIBILITY.md) 說明當時的負載，並包含本報告早期版本中各實驗的命令。

```bash
export ALL=baseline,v1.0.0,v1.1.0,v1.2.0,v1.3.0,v2.0.0,v2.0.0-restfix,v2.0.0-ctorfix,v2.0.0-usesitefix,v2.0.0-allfixes
export NEXT=v2.0.0,bd0fe74d3,fc90becff
export P=results/raw/subsequent-revisions

# EXP-1
$RUN $S/correctness.mts results/raw/correctness $ALL
$RUN $S/correctness.mts $P/correctness $NEXT
# EXP-2 and EXP-3
for c in libs packages sources tests; do $RUN $S/realworld.mts $c $NEXT $P/realworld/$c.json; done
# EXP-4
$RUN $S/review-symptoms.mts tsc,$NEXT $P/review/review-symptoms.json
# EXP-5
$RUN $S/post-review-probes.mts $NEXT $P/review/probes.json
# EXP-6
$RUN $S/subsequent-revisions.mts cases $NEXT $P/cases.json
# EXP-7
$RUN $S/tuple-rest.mts $P/correctness/tuple-rest.json $NEXT
# EXP-8, prints its result
$S/void-omission.sh
# EXP-9
$RUN $S/bound-designs.mts results/raw/post-review/budget/designs.json
# EXP-10, prints its result
experiments/regression/verify-correction.sh experiments/regression/all-corrections
# EXP-11, writes to results/raw/backends
$S/backends.sh 1 fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8
# EXP-12, writes to results/raw/benchmarks
$S/run-benchmarks.sh
# EXP-13
$RUN --expose-gc --max-semi-space-size=512 $S/subsequent-revisions.mts cost ${NEXT#*,} $P/cost-idle.json
# EXP-14
M=results/raw/many-members
$RUN $S/many-members.mts decide ${NEXT#*,} $M/decisions.json
for i in 1 2 3 4 5 6; do $RUN $S/many-members.mts random ${NEXT#*,} $M/random-$i.json $i 200; done
$RUN $S/real-class-types.mts $M/real-class-types.json
$RUN $S/many-members.mts cost ${NEXT#*,} $M/cost.json 3 O1,O2,O3,O4,B1000.1,B1000.11,A7,A14,A15,A16,A17,A18,A19,A20,S1,S2,S3,S4
$RUN $S/many-members.mts memory ${NEXT#*,} $M/memory.json 3 A19,A20
```

最後的命令產生摘要，並把重新執行的結果與已記錄的結果進行比較，其中 `<recorded>` 是本儲存庫未經變更的副本。比較時忽略持續時間和堆疊追蹤：

```bash
python3 $S/summarize-correctness.py results/raw/correctness/cases.json results/processed/correctness-matrix.csv results/summaries/correctness.md
python3 $S/summarize-subsequent-revisions.py
python3 $S/summarize-many-members.py
python3 scripts/compare-results.py <recorded>/results/raw results/raw
```

<a id="datasets"></a>

## 資料集

| 資料集 | 規模 | 位置 |
| --- | --- | --- |
| 人工建構案例集 | 97 個案例，93 個已判定，4 個有歧義 | [`correctness-cases.mts`](experiments/regression/correctness-cases.mts) |
| 真實程式碼語料 | 223 個檔案中的 1,377 處，1,374 處已判定，3 處有歧義 | [`realworld-occurrences.csv`](results/processed/realworld-occurrences.csv) |
| 參考分類 | 27 個接收宣告，附規則與理由 | [`realworld-classification.json`](experiments/datasets/realworld-classification.json) |
| 編譯器見證程式 | 佐證該分類的程式 | [`realworld-witnesses.json`](experiments/datasets/realworld-witnesses.json) |
| 審查案例與探測案例 | 15 個和 12 個程式 | [`review-symptoms.mts`](experiments/scripts/review-symptoms.mts)、[`post-review-probes.mts`](experiments/scripts/post-review-probes.mts) |
| 欄位與推論型別 | 36 個欄位、17 個有限型別和 10 個無限型別、8 個含有大量欄位的類別 | [`subsequent-revisions.mts`](experiments/scripts/subsequent-revisions.mts)、[`field-shapes.json`](experiments/regression/field-shapes.json) |
| 含有大量成員的類別 | 78 個位於上限附近的程式，13 個型別總數在 5,000 左右的程式，32 個對抗性程式和 4 個一般程式，2 個以兩種順序書寫的程式，1,200 個隨機類別 | [`many-members.mts`](experiments/scripts/many-members.mts) |

**來源與收集。** 人工建構案例來自議題 #8113 及其討論、更早的議題、該規則的文件與測試，以及該分析的邊界情形。真實程式碼語料由 typescript-eslint 的原始檔（4 處）、TypeScript 的程式庫宣告與 `@types/node`（346 處），以及 11 個已安裝套件的宣告檔（1,027 處）構成。

**納入與排除。** 這些檔案中的每個 `void` 型別引數和型別參數的每個 `void` 預設值均被納入。該規則自身測試中的程式碼片段作為另一語料進行檢查，但不屬於這 1,377 處，因為它們沒有自己的分類。

**標註。** 這 1,377 處由 27 個宣告接收。作者對每個宣告進行人工分類，並記錄所適用的規則和理由。對於依賴參數規則或依賴不存在有意義使用的分類，有經編譯器檢查的程式作為佐證。

**參考語意。** 由議題 #8113 導出的八條規則 R1 至 R8 定義預期判定（[第 4.3 節](report/technical-report.zh-TW.md#sec-reference)）。若這些規則不能判定某個觀測，則該觀測*有歧義*；此類觀測單獨報告，不計入統計。

**格式。** 案例為 TypeScript 物件，包含識別碼、程式、預期的報告數和規則。各處出現以資料列表示，包含檔案、位置、接收宣告、預期判定以及每個建置版本的結果。[附錄 C](report/technical-report.zh-TW.md#app-datasets) 描述其建構方式。

**局限。** 案例的選取和宣告的分類均由一人完成。語料包含宣告檔和一個專案的原始檔，不包含應用程式碼。`Promise` 佔其中各處出現的 70 %。

**可用性與授權。** 這些資料集是本儲存庫的一部分，採用 MIT 授權條款。本儲存庫不再分發第三方套件；指令稿從已安裝的簽出目錄中讀取它們。[LICENSES.md](LICENSES.md) 列出所包含的第三方材料。

<a id="repository-structure"></a>

## 儲存庫結構

| 路徑 | 內容 |
| --- | --- |
| [`report`](report) | 三種語言的報告（PDF 與 Markdown）、LaTeX 原始檔和 `build.sh` |
| [`figures`](figures) | 三種語言的插圖，以及由結果繪製插圖的指令稿 |
| [`experiments/scripts`](experiments/scripts) | 用於產生建置版本、執行實驗和彙總結果的指令稿 |
| [`experiments/regression`](experiments/regression) | 人工建構案例集、類別欄位、原型修正的修補檔 |
| [`experiments/datasets`](experiments/datasets) | 參考分類、編譯器見證程式、該規則的測試檔 |
| [`experiments/benchmarks`](experiments/benchmarks) | 合成情境的產生器 |
| [`results`](results) | 原始結果、處理後的表格、摘要 |
| [`evidence`](evidence) | 保存的 GitHub 回應、持續整合日誌、實作歷史、驗證記錄 |
| [`references`](references) | 所引文獻的中繼資料、所引網頁的存取記錄 |
| [`scripts`](scripts) | 報告表格、程式碼摘錄和 Markdown 版本的產生器；儲存庫檢查 |

`SHA256SUMS` 包含其他每個檔案的總和檢查碼。

<a id="limitations"></a>

## 局限性與效度威脅

- **內部效度。** 測量期間該機器上執行著其他程式，且處理器發生降頻。因此，只比較同一次執行中各建置版本的時間。更晚的建置版本的代價已在閒置的機器上重複測量：EXP-13 首次執行的時間為重複測量的 1.7 至 10.6 倍。修正、案例和評估出自同一作者（[第 11.1 節](report/technical-report.zh-TW.md#sec-threats-internal)）。
- **外部效度。** 真實程式碼語料來自一個專案及其相依套件，不包含應用程式碼。其中沒有任何一處執行到所修正的程式碼。這些結果不能用於估計其他專案上的精確率或召回率（[第 11.2 節](report/technical-report.zh-TW.md#sec-threats-external)）。
- **建構效度。** 參考語意是作者對議題 #8113 的解讀。若維護者作出不同的決定，各項計數會隨之改變。宣告由一名標註者分類，沒有第二名評判者（[第 11.3 節](report/technical-report.zh-TW.md#sec-threats-construct)）。
- **可重現性。** 對於固定的提交和相依套件版本，判定是確定性的。時間則不然，而且發生堆疊溢位的位置取決於 Node.js 及其堆疊大小。三個本地變體和被否決的設計的原始碼未公開，因此其所記錄的結果無法重現。為依成員上限記錄的判定已用公開提交 `cbd1deb0a` 重複得到（[第 11.4 節](report/technical-report.zh-TW.md#sec-threats-reproducibility)）。
- **實作。** 該分析評判宣告，而不對其進行實例化。它會漏掉取決於實例化、取決於一個成員中同一宣告的 50 個以上型別、取決於一個類別中的 5,000 個以上型別，或取決於缺陷 D1 和 D3 的無效用法（[第 10.6 節](report/technical-report.zh-TW.md#sec-pr-remaining)和[第 12.2 節](report/technical-report.zh-TW.md#sec-limits-declaration)）。

<a id="upstream-contribution"></a>

## 上游貢獻

2026-12-25 08:54:56 UTC 檢視到的狀態（[保存的回應](evidence/github/raw/head-cbd1deb0a-2026-12-25)）：議題 [#8113](https://github.com/typescript-eslint/typescript-eslint/issues/8113) 處於開啟狀態。拉取請求 [#13433](https://github.com/typescript-eslint/typescript-eslint/pull/13433) 處於開啟狀態，需要審查，尚未合併。該專案的一名成員為其加入了 *DO NOT MERGE* 和 *breaking change* 標籤。在其最新提交 `cbd1deb0a` 上，全部 34 項檢查均通過。

| 階段 | 參考 | 狀態 |
| --- | --- | --- |
| 原始提議 | 議題 #8113 | 開啟；由 typescript-eslint 的維護者和貢獻者撰寫 |
| 已提交並受審查的實作 | `7e62194e0`（v2.0.0） | 由貢獻者 [@hoanle0126](https://github.com/hoanle0126) 於 2026-12-20 審查，含四條評論 |
| 拉取請求中的後續修訂 | `bd0fe74d3` 至 `cbd1deb0a`（所提交的候選版本） | 已公開；尚無審查者回應 |
| 本地實驗 | 共用上限（`6a02639a7`）、選擇性上限（`46521b69b`）、選擇性依成員上限（`3b4194e56`）、十種被否決的設計 | 未公開，也未提出；作為供研究之用的備選方案保留，此處僅記錄其結果 |
| 所提交的候選版本的最初提交 | 依成員上限（`a30589dd9`） | 未公開；原始碼樹與 `cbd1deb0a` 相同（[記錄](evidence/implementation/submitted-candidate.json)） |
| 原型修正 | 針對 D1 至 D3 的修補檔 | 實驗，未提出；[修補檔](experiments/regression) |
| 已接受或已合併的變更 | 無 | 無 |

該審查報告了五個缺陷，即 RV1 至 RV5。作者已對其作出修正，並將四個審查討論串標記為已解決；審查者尚未確認這些修正。

| 發現 | v2.0.0 中的缺陷 | 在 `cbd1deb0a` 處的狀態 |
| --- | --- | --- |
| RV1 | `no-unnecessary-type-arguments` 的自動修復移除 `typeof import()` 所必要的型別引數 | 已修正 |
| RV2（即 D2） | 若類別宣告了建構函式，則不檢查 `new` 的型別引數 | 已修正；由變數持有的類別運算式仍未檢查 |
| RV3 | 對保存函式的類別欄位的誤報 | 已修正 |
| RV4 | 判定取決於成員的順序 | 已修正 |
| RV5 | 遞迴推論型別導致堆疊溢位 | 以預算修正，由此引入漏報 |
| D1 | 必要的元組其餘參數被視為可選參數 | **未解決** |
| D3 | 參數規則也適用於泛型呼叫，而 TypeScript 在此處不允許省略 | **未解決** |

超出上限的已知漏報同樣存在：一個成員中同一宣告的型別超過 50 個，以及一個類別中的型別超過 5,000 個，後者由 `cbd1deb0a` 引入。若許多成員共用同一大型型別，這些上限並不限制時間；也沒有證據表明在真實程式碼中有所改進（[第 10.6 節](report/technical-report.zh-TW.md#sec-pr-remaining)和[第 12.2 節](report/technical-report.zh-TW.md#sec-limits-declaration)）。

基線規則、該提議以及許多想法是 typescript-eslint 維護者和貢獻者的工作（[第 1.4 節](report/technical-report.zh-TW.md#sec-attribution)）。作者的貢獻是該拉取請求中的實作、參考語意、實驗和分析。該實作、實驗和報告是在作者的指導與審查下，使用 AI 輔助工具開發的。

<a id="downloads"></a>

## 下載

| 資源 | English | 简体中文 | 繁體中文 |
| --- | --- | --- | --- |
| 技術報告 1.2.0，PDF | [PDF](report/technical-report.pdf) | [PDF](report/technical-report.zh-CN.pdf) | [PDF](report/technical-report.zh-TW.pdf) |
| 技術報告 1.2.0，線上版 | [Markdown](report/technical-report.md) | [Markdown](report/technical-report.zh-CN.md) | [Markdown](report/technical-report.zh-TW.md) |
| README | [README.md](README.md) | [README.zh-CN.md](README.zh-CN.md) | [README.zh-TW.md](README.zh-TW.md) |

| 公開發布的版本 | 檔案 |
| --- | --- |
| [v1.2.0](https://github.com/samsonliu11/typescript-void-static-analysis/releases/tag/v1.2.0)，三種語言 | 報告（PDF）：[英文版，120 頁](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.2.0/technical-report.pdf)、[簡體中文版，120 頁](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.2.0/technical-report.zh-CN.pdf)、[繁體中文版，122 頁](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.2.0/technical-report.zh-TW.pdf)；[含資料與指令稿的封存檔（ZIP）](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.2.0/typescript-void-static-analysis-v1.2.0.zip)、[封存檔的總和檢查碼](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.2.0/typescript-void-static-analysis-v1.2.0.zip.sha256)、[封存檔內各檔案的總和檢查碼](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.2.0/SHA256SUMS) |
| [v1.1.0](https://github.com/samsonliu11/typescript-void-static-analysis/releases/tag/v1.1.0)，僅英文 | [報告（PDF，91 頁）](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.1.0/technical-report.pdf)、[含資料與指令稿的封存檔（ZIP）](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.1.0/typescript-void-static-analysis-v1.1.0.zip)、[總和檢查碼](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.1.0/SHA256SUMS) |

報告的版本與實作的版本不同：報告本文中的 v1.0.0 至 v2.0.0 是該程式碼檢查規則的版本。

<a id="citation"></a>

## 引用

```bibtex
@techreport{liu2026void,
  author = {Liu, Samson},
  title  = {Type-Aware Static Analysis of Void Type Usage in {TypeScript}: Design, Implementation, and Empirical Evaluation},
  number = {TR-VOID-13433},
  year   = {2026},
  month  = dec,
  note   = {Version 1.2.0},
  url    = {https://github.com/samsonliu11/typescript-void-static-analysis}
}
```

[CITATION.cff](CITATION.cff) 包含相同的資料。「技術報告」指的是文獻形式：沒有任何機構發布或審查過它。

<a id="license"></a>

## 授權條款

[MIT](LICENSE)，[LICENSES.md](LICENSES.md) 所列的第三方材料除外。報告的版式使用北方機器人實驗室（Northern Robotics Laboratory）的[技術報告範本](https://github.com/norlab-ulaval/template-technicalReport)（MIT 授權條款）。這並不意味著存在隸屬關係或獲得其認可。
