<h1 align="center">TypeScript 中 void 类型用法的类型感知静态分析</h1>

<p align="center"><strong>设计、实现与实证评估</strong></p>

<p align="center">
  Samson Liu<br>
  技术报告 TR-VOID-13433 · 版本 1.2.0 · 2026 年 12 月 25 日<br>
  独立研究
</p>

<p align="center">
  <a href="#technical-report">技术报告</a> |
  <a href="report/technical-report.zh-CN.pdf">PDF</a> |
  <a href="https://github.com/samsonliu11/typescript-eslint/tree/feat/advanced-void-analysis/packages/eslint-plugin/src">实现</a> |
  <a href="#datasets">数据集</a> |
  <a href="#evaluation">实验评估</a> |
  <a href="#reproduction">复现</a> |
  <a href="#downloads">下载</a> |
  <a href="#citation">引用</a>
</p>

<p align="center">
  <a href="README.md">English</a> |
  简体中文 |
  <a href="README.zh-TW.md">繁體中文</a>
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-blue"></a>
  <a href="https://github.com/samsonliu11/typescript-void-static-analysis/releases/tag/v1.2.0"><img alt="Release: v1.2.0" src="https://img.shields.io/badge/Release-v1.2.0-blue"></a>
  <a href="REPRODUCIBILITY.md"><img alt="Reproducibility: documented" src="https://img.shields.io/badge/Reproducibility-documented-blue"></a>
</p>

---

<a id="overview"></a>

## 概述

本仓库包含一份关于 TypeScript 中 `void` 的类型感知静态分析的技术报告，以及该报告所依据的数据集、脚本、原始结果和证据。

**问题。** `void` 作为返回类型时有意义，在其他位置上则很少有意义。typescript-eslint 的规则 [`no-invalid-void-type`](https://typescript-eslint.io/rules/no-invalid-void-type/) 报告其他用法。对于 `Container<void>` 这样的类型实参，答案取决于 `Container` 的声明如何使用其类型参数。

**现有行为。** 已发布的规则仅依据语法判定类型实参，并不读取该声明。在下面的程序中，它的三个判定有两个是错误的：

```ts
type Container<T> = { value: T }; // T 是所存储数据的类型
type Callback<T> = () => T; // T 是返回类型
declare function create<T>(): T; // T 是返回类型

type A = Container<void>; // 已发布的规则：接受    类型感知规则：报告
type B = Callback<void>; //  已发布的规则：接受    类型感知规则：接受
create<void>(); //           已发布的规则：报告    类型感知规则：接受
```

**研究动机。** typescript-eslint 的议题 [#8113](https://github.com/typescript-eslint/typescript-eslint/issues/8113) 提议改用类型信息。拉取请求 [#13433](https://github.com/typescript-eslint/typescript-eslint/pull/13433) 实现了该提议。

**范围。** 本报告描述该算法，并评估其正确性、代价和尚存的缺陷。报告涉及一条代码检查规则，并依据由该议题导出的参考语义对其进行评判。所得结果描述的是所考察的程序，不能推广到一般的 TypeScript 代码。

> [!IMPORTANT]
> 在最后一次查看时（2026-12-25T08:54:56Z），拉取请求 #13433 **处于开放状态，正在评审，尚未合并**。本报告是独立报告，不是 typescript-eslint 项目的出版物，也没有维护者接受该设计。

<a id="technical-report"></a>

## 技术报告

| | |
| --- | --- |
| 标题 | TypeScript 中 void 类型用法的类型感知静态分析：设计、实现与实证评估 |
| 作者 | Samson Liu（[@samsonliu11](https://github.com/samsonliu11)） |
| 编号 | TR-VOID-13433 |
| 版本 | 1.2.0，2026 年 12 月 25 日（[变更记录](CHANGELOG.md)） |
| 英文版 | [PDF](report/technical-report.pdf)（120 页）· [在线版](report/technical-report.md) |
| 简体中文版 | [PDF](report/technical-report.zh-CN.pdf)（120 页）· [在线版](report/technical-report.zh-CN.md) |
| 繁体中文版 | [PDF](report/technical-report.zh-TW.pdf)（122 页）· [在线版](report/technical-report.zh-TW.md) |
| 范围 | 已发布的规则、提议、实现、对实现的评估及其尚存的缺陷 |
| 发表状态 | 独立技术报告，未经同行评审；发布版本为 [v1.2.0](https://github.com/samsonliu11/typescript-void-static-analysis/releases/tag/v1.2.0) |

以英文版为准。两个中文版是完整译本，其章节、表格、插图和数值均与英文版相同。

<a id="research-questions"></a>

## 研究问题

编号与报告一致（[第 1.3 节](report/technical-report.zh-CN.md#sec-rqs)）。

| | 问题 | 报告章节 |
| --- | --- | --- |
| RQ1 | 原有规则如何工作？ | [2.5](report/technical-report.zh-CN.md#sec-baseline) |
| RQ2 | 为什么语法层面的判定不足以处理类型实参？ | [2.5.3](report/technical-report.zh-CN.md#sec-baseline-limits)、[8.1](report/technical-report.zh-CN.md#sec-suite-results) |
| RQ3 | TypeScript 的哪些变化塑造了这一问题？ | [2.1](report/technical-report.zh-CN.md#sec-ts-types) 至 [2.3](report/technical-report.zh-CN.md#sec-generic-params) |
| RQ4 | 早期贡献者报告了哪些问题，又提出了哪些方案？ | [2.6.1](report/technical-report.zh-CN.md#sec-history-issues) |
| RQ5 | #8113 提出了哪些要求？ | [2.6.2](report/technical-report.zh-CN.md#sec-history-8113)、[13.2](report/technical-report.zh-CN.md#sec-objectives) |
| RQ6 | 相对于上游基线，#13433 引入了什么？ | [6.1](report/technical-report.zh-CN.md#sec-architecture)、[6.5](report/technical-report.zh-CN.md#sec-milestones) |
| RQ7 | 该分析如何作出判定，其渐近代价是多少？ | [5](report/technical-report.zh-CN.md#sec-approach) |
| RQ8 | 哪些改进可以测量，幅度有多大？ | [8.1](report/technical-report.zh-CN.md#sec-suite-results)、[8.2](report/technical-report.zh-CN.md#sec-realworld)、[8.4](report/technical-report.zh-CN.md#sec-adversarial)、[8.7](report/technical-report.zh-CN.md#sec-variants-results) |
| RQ9 | 该分析的时间与内存代价是多少？ | [8.5](report/technical-report.zh-CN.md#sec-experiments)、[8.6](report/technical-report.zh-CN.md#sec-exp-memory)、[9.4](report/technical-report.zh-CN.md#sec-computational-cost) |
| RQ10 | 它在哪些地方是错误或不完整的，可以如何修正？ | [10](report/technical-report.zh-CN.md#sec-errors)、[12](report/technical-report.zh-CN.md#sec-limitations) |

<a id="approach"></a>

## 分析方法

对于每个 `void` 类型实参，该分析找出接收它的类型参数，并判定该类型参数如何被使用。若未找到有意义的使用，则报告该 `void`。

![v2.0.0 中该实现的模块](figures/generated/zh-CN/fig02-proposed-architecture.png)

- **类型参数的使用。** 若某处使用赋予 `void` 意义，则该使用是有意义的：返回类型、数组或元组的元素、函数的最后一个必需参数，或 `this` 参数（[第 4.3 节](report/technical-report.zh-CN.md#sec-reference)）。
- **声明分析。** 类型参数的使用从其所有者的各处声明中收集。首先读取写出的类型；只有当写出的类型不足以得出结论时，才解析由编译器推断的类型（[第 5.2 节](report/technical-report.zh-CN.md#sec-arch-uses)）。
- **类型参数传播。** 若类型参数被继续传递给另一个声明，如 `type Handler<T> = Box<T>`，则依据接收它的类型参数的使用进行判定（[第 5.3 节](report/technical-report.zh-CN.md#sec-propagation)）。
- **图表示。** 类型参数为节点，继续传递为有向边。若能到达一个具有有意义使用的节点，则接受该 `void`（[第 5.4 节](report/technical-report.zh-CN.md#sec-graph)）。
- **环的处理。** 递归声明会产生环。搜索对每个类型参数至多访问一次（[第 5.6 节](report/technical-report.zh-CN.md#sec-search)）。
- **递归类型。** 推断类型的遍历使用队列，以及由类型与位置的二元组构成的已访问集合。受评审版本使用递归，且已访问集合只包含类型（[第 5.5 节](report/technical-report.zh-CN.md#sec-uses-inferred)）。
- **记忆化。** 使用情况和判定结果在一个 TypeScript 程序的生命周期内缓存，因此共享声明的文件也共享这些结果（[第 5.7 节](report/technical-report.zh-CN.md#sec-caches)）。
- **分析预算与终止性。** 搜索对每个声明至多展开 50 个类型。所提交的候选版本 `cbd1deb0a` 对类的每个成员分别计数，并为整个类增加 5,000 个不同类型的上限。因此，对于无限展开的类型，搜索也能终止；达到上限时接受该 `void`（[第 5.8 节](report/technical-report.zh-CN.md#sec-termination)）。
- **编译器集成。** 该分析使用公开的 TypeScript 编译器 API 和 typescript-eslint 的解析器服务。没有类型信息时，该规则不检查类型实参（[第 6.2 节](report/technical-report.zh-CN.md#sec-compiler-api)和[第 6.4 节](report/technical-report.zh-CN.md#sec-arch-rule)）。

设有 $n$ 个类型参数、$m$ 条边和 $q$ 个待判定的类型实参，则所有搜索总共需要 $O(q(n+m))$ 步（[第 5.8.3 节](report/technical-report.zh-CN.md#sec-complexity)）。

<a id="evaluation"></a>

## 实验评估

各构建版本以其提交标识。不同构建版本的结果从不合并。

| 构建版本 | 提交 | 状态 |
| --- | --- | --- |
| 基线 | `05c212380` | 已发布的上游规则 |
| v2.0.0 | `7e62194e0` | 受评审版本 |
| `bd0fe74d3` | `bd0fe74d3` | 评审之后的修正；已在拉取请求中公开，未经评审 |
| `fc90becff` | `fc90becff` | 拉取请求中较早的提交，未经评审 |
| `cbd1deb0a`：按成员上限 | `cbd1deb0a`，以源代码树相同的本地提交 `a30589dd9` 测量 | **所提交的候选版本**，拉取请求的最新提交，未经评审 |
| 三个本地变体：共享上限、选择性上限、选择性按成员上限 | `fc90becff` 之上的本地提交 | 研究变体；未公开，且不属于该拉取请求 |

### 人工构造用例集

共 97 个用例，分为 11 个类别，其中 93 个可由参考语义判定，4 个有歧义（[第 8.1 节](report/technical-report.zh-CN.md#sec-suite-results)）。

| 构建版本 | TP | FP | TN | FN | 未运行 | 精确率 | 召回率 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 基线 | 13 | 11 | 37 | 27 | 5 | 0.542 | 0.325 |
| v2.0.0 | 33 | 0 | 52 | 8 | 0 | 1.000 | 0.805 |
| `bd0fe74d3` | 34 | 0 | 52 | 7 | 0 | 1.000 | 0.829 |
| `fc90becff` | 34 | 0 | 52 | 7 | 0 | 1.000 | 0.829 |
| 四个上限变体 | 34 | 0 | 52 | 7 | 0 | 1.000 | 0.829 |

### 真实代码评估

223 个文件中的 1,377 处 `void` 类型实参与默认值，其中 3 处有歧义（[第 8.2 节](report/technical-report.zh-CN.md#sec-realworld)）。

| 构建版本 | TP | FP | TN | FN | 精确率 | 召回率 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 基线 | 0 | 0 | 1,316 | 58 | 不适用 | 0.000 |
| v2.0.0 及所有更晚的构建版本 | 58 | 0 | 1,316 | 0 | 1.000 | 1.000 |

这 1,377 处中没有任何一处触及评审之后所修正的代码。更晚的构建版本结果相同，这是没有出现回归的证据，而不是改进的证据。

![各构建版本在人工构造用例集和真实代码上的结果](figures/generated/zh-CN/fig08-diagnostic-behavior.png)

### 回归测试

在 `fc90becff` 处，两条规则的测试在三种解析器后端上均通过：经典的 TypeScript 后端通过 458 个，tsgo 和 tsrs 各通过 454 个、跳过 4 个（[第 8.3 节](report/technical-report.zh-CN.md#sec-regression)）。取自该规则自身测试的 574 个检查单元，在 v2.0.0 和所有更晚的构建版本上得到相同的报告。

### 对抗性用例

下表列出在为使分析失败而编写的程序上的错误判定（[第 8.4 节](report/technical-report.zh-CN.md#sec-adversarial)）。*未结束*表示分析使栈溢出或耗尽了堆。

| 程序 | v2.0.0 | `bd0fe74d3` | `fc90becff` | 共享上限 | 选择性上限 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 由评审得出的 15 个用例 | 7 | 0 | 0 | 0 | 0 |
| 针对修正的 12 个探测用例 | 9 | 6 | 2 | 1 | 1 |
| 36 个类字段 | 25 误报 | 24 误报 | 0 | 0 | 0 |
| 17 个有限推断类型 | 0 | 10 漏报 | 10 漏报 | 3 漏报 | 1 漏报 |
| 10 个无限推断类型 | 10 未结束 | 0 | 0 | 0 | 0 |
| 8 个含有大量字段的类 | 0 | 0 | 2 漏报 | 0 | 0 |

v2.0.0 在评审用例上的七次失败中，六次是错误判定，第七次是该代码检查规则在一个编译器能够接受的程序上发生的栈溢出。编译器自身溢出的程序单独记录（[第 10.5 节](report/technical-report.zh-CN.md#sec-errors-compiler)）。

### 性能评估

该规则冷检查时间的中位数，于 2026-12-20 在 Intel Core i9-9880H 上测得，涵盖截至 v2.0.0 的构建版本（[第 8.5 节](report/technical-report.zh-CN.md#sec-experiments)）。

| 程序 | 基线 | v2.0.0 |
| --- | ---: | ---: |
| 不含 `void` 类型实参 | 75.2 ms | 74.8 ms |
| 1,000 次带有 `void` 类型实参的调用 | 32.4 ms | 66.7 ms |
| 300 个推断的返回类型，17 个合成场景中开销最大 | 41.9 ms | 160.1 ms |
| typescript-eslint 的 248 个源文件 | 381.6 ms | 380.8 ms |

按程序缓存（v1.3.0）使 80 个共享声明的文件的冷检查时间由 439.5 ms 降至 86.1 ms。这些实验没有测量 `bd0fe74d3` 和 `fc90becff` 的性能。另一次运行对更晚的构建版本进行了相互比较（[第 8.7.3 节](report/technical-report.zh-CN.md#sec-later-cost)）。

### 资源消耗

在分配内存最多的场景中，冷检查在 v1.2.0 处分配 57.0 MB，自 v1.3.0 起为 22.8 MB。在 9 次测量中的 8 次，缓存没有使 TypeScript 程序在最后一次使用之后继续存活；那一次例外在重复测量中没有再次出现（[第 8.6 节](report/technical-report.zh-CN.md#sec-exp-memory)）。

### 对抗性程序上的代价

这些程序是为使搜索承受压力而编写的，不能说明普通代码的情形。在最大的枢纽图（1,600 个类型参数）上，冷检查在 v2.0.0 处为 745.1 ms，在基线处为 127.4 ms，且时间呈二次增长（[第 8.5.5 节](report/technical-report.zh-CN.md#sec-exp-f)）。

更晚的构建版本在推断类型上进行了比较（[第 8.7.3 节](report/technical-report.zh-CN.md#sec-later-cost)）。对于无限展开的类型，共享上限的时间最多为 `bd0fe74d3` 的 9.9 倍，堆增长量最多为 12.3 倍；选择性上限的时间为其 0.49 至 1.71 倍，按成员上限为 0.43 至 1.22 倍。这些程序没有显示选择性上限的最坏情形。它对类的每个推断成员和每个声明分别计数，没有任何上限涵盖整个类；因此，若一个类有许多成员，且其类型来自许多声明，工作量就会成倍增加。

含有大量成员的类显示了这一点（[第 8.7.4 节](report/technical-report.zh-CN.md#sec-many-members)）。对一个有 100 个字段、每个字段的类型来自 100 个声明的类进行一次检查，其代价如下（在空闲的机器上五次运行的中位数；堆增长量为 512 MB 半空间下三次运行的中位数）：

| | `bd0fe74d3` | `fc90becff` | 共享上限 | 选择性上限 | 按成员上限 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 处理器指令数（十亿） | 1.8 | 3.0 | 2.4 | 30.4 | 2.6 |
| 检查器创建的类型数 | 1 | 12,346 | 4,206 | 615,946 | 7,690 |
| 用时（s） | 0.01 | 0.13 | 0.10 | 2.3 | 0.09 |
| 堆增长量（MB） | 5 | 43 | 21 | 790 | 26 |
| 无效的 `void` | 已报告 | 漏报 | 漏报 | 已报告 | 漏报 |

这些数值不能与上文的时间比较；指令数包括加载该规则。时间在很大程度上取决于机器的负载：选择性上限较早在负载下的单次运行用时 6.7 s；若以 100 个方法代替字段，则为 10.0 s（在空闲的机器上为 2.7 s）。`bd0fe74d3` 能发现无效的 `void`，是因为它不查看字段；出于同样的原因，它会错误地报告有效的类。按成员上限以涵盖整个类的第二个上限避免了选择性上限的代价，但它漏掉无效的 `void`，漏掉 `fc90becff` 能够报告的某些含有超过 5,000 个类型的类，并且在许多成员具有同一类型时不限制时间。没有任何变体在每个方面都优于 `fc90becff`。在所检查的源代码中，没有任何类接近这些上限中的任何一个。按成员上限已作为 `cbd1deb0a` 公开；其余变体均未公开。

在提交之前，又在 712 个程序上将按成员上限与 `fc90becff` 作了一次比较。它修正了 145 个漏报，并丢失九个报告，后者均出现在需要超过 5,000 个不同类型的类中。在参考语义能够判定的 677 个程序上，两个构建版本都没有误报。在真实代码中的 1,377 处用法上没有任何变化，因为其中没有一处触及有差异的代码。

<a id="requirements"></a>

## 环境要求

| 用途 | 要求 |
| --- | --- |
| 检查文件与报告中的数值 | Python 3.9 或更高版本，仅需标准库 |
| 重复实验 | Node.js 25.9.0，或支持 `--experimental-strip-types` 的其他版本；pnpm；Git；Bash；Python 3（使用的是 3.12.9） |
| 编译器与代码检查工具 | TypeScript 6.0.3、ESLint 10.16.0 和 `@typescript-eslint/parser` 8.76.0，随下述检出目录一并安装；部分较晚的运行使用 ESLint 10.17.0 和解析器 8.77.0 |
| 构建各 PDF 版本 | TeX Live；中文版还需要 XeTeX 和 Noto CJK 字体（[BUILD.md](BUILD.md)） |
| 操作系统 | 所有已记录的结果均在 macOS 14.2.1 上得出；未在 Linux 或 Windows 上尝试过这些脚本 |
| 硬件 | Intel Core i9-9880H，16 GB 内存 |
| 磁盘空间 | 约 2 GB，其中检出目录 1.1 GB，各构建版本 0.1 GB |

[附录 B](report/technical-report.zh-CN.md#app-dependencies) 列出所有版本。

<a id="setup"></a>

## 环境配置

克隆本仓库。若只检查已记录的结果，这一步已足够：

```bash
git clone https://github.com/samsonliu11/typescript-void-static-analysis.git
cd typescript-void-static-analysis
```

实验还需要检出作者的 [typescript-eslint 派生仓库](https://github.com/samsonliu11/typescript-eslint)，其中包含所研究的各个提交。真实代码语料就是该检出目录中的源文件和已安装的软件包，因此必须恰好检出以下提交：

```bash
git clone https://github.com/samsonliu11/typescript-eslint.git ../typescript-eslint
cd ../typescript-eslint
git checkout --detach 7e62194e0f5b3c62c510092b26286acbb96424b5
pnpm install && pnpm run build
cd ../typescript-void-static-analysis
```

配置环境。这些命令针对 Bash 编写；zsh 不会把 `$RUN` 拆分为多个词。脚本只读取该检出目录，从不写入；规则的各构建版本写入 `VOID_WORK`：

```bash
export TSESLINT_REPO=$(cd ../typescript-eslint && pwd)
export VOID_WORK=$(mktemp -d)
export S=experiments/scripts
export RUN="node --no-warnings --experimental-strip-types"
```

准备各实现版本，它们从该检出目录的相应提交中提取：

```bash
$S/build-variants.sh
```

验证安装。该命令输出一个示例文件中每个类型参数的使用情况；前三行属于图 4 和图 6 的示例：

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

**输入。** `explain-uses.mts` 接受一个构建版本和一个 TypeScript 文件，并输出该文件中每个类型参数的使用情况。可选的第三个参数把输出限制在给定的声明上：

```bash
$RUN $S/explain-uses.mts fc90becff path/to/file.ts Container,Callback
```

**执行。** 评估脚本接受以逗号分隔的构建版本列表，并写入一个 JSON 文件或目录：

```bash
$RUN $S/correctness.mts results/raw/correctness baseline,v2.0.0
$RUN $S/realworld.mts libs baseline,v2.0.0 results/raw/realworld/libs.json
```

**输出。** 原始结果写入 `results/raw`。由此生成的 Markdown 和 JSON 摘要位于 `results/summaries`，CSV 表格位于 `results/processed`。每个原始文件都记录 Node.js、TypeScript、ESLint 和解析器的版本。

**配置。**

| 名称 | 类别 | 含义 |
| --- | --- | --- |
| `TSESLINT_REPO` | 环境变量 | typescript-eslint 的检出目录，只读取 |
| `VOID_WORK` | 环境变量 | 存放规则各构建版本的目录 |
| `VOID_BUDGET` | 环境变量 | 构建版本 `bd0fe74d3-budget` 的预算；默认为 50 |
| `<variants>` | 参数 | 由 `build-variants.sh` 生成的构建版本，例如 `baseline,v2.0.0,fc90becff` |
| `<corpus>` | `realworld.mts` 的参数 | `sources`、`libs`、`packages` 或 `tests` |
| `<suite>` | `run-benchmarks.sh` 的参数 | `synthetic`、`syntax`、`depth`、`graph`、`shared`、`files`、`options`、`realistic`、`coldstart` 或 `memory`；默认为全部 |

[附录 B.4](report/technical-report.zh-CN.md#tab-options) 描述该代码检查规则自身的选项。

<a id="reproduction"></a>

## 复现实验

### 快速验证

以下命令依据校验和检查每个文件，并由原始结果重新计算报告中的数值。它们只需要 Python 3.9 或更高版本，用时不到一分钟：

```bash
shasum -a 256 -c SHA256SUMS --quiet
python3 scripts/check-repository.py
```

### 完整复现

下列实验使用[环境配置](#setup)中的环境。它们会覆盖 `results/` 中已记录的文件，因此应在本仓库的副本中运行。EXP-1 至 EXP-10 是确定性的：每次运行都给出相同的判定。

| 实验 | RQ | 数据集 | 构建版本 | 预期结果 | 报告章节 | 运行时间 |
| --- | --- | --- | --- | --- | --- | ---: |
| EXP-1 人工构造用例集 | RQ2、RQ8 | 97 个用例 | `$ALL`、`$NEXT` | 表 13 和表 14 | [8.1](report/technical-report.zh-CN.md#sec-suite-results) | 4 min 41 s |
| EXP-2 真实代码 | RQ8 | `libs`、`packages`、`sources` | `$NEXT` | 58 处中报告 58 处，无误报（表 15） | [8.2](report/technical-report.zh-CN.md#sec-realworld) | 18 min 15 s |
| EXP-3 该规则自身的测试 | RQ8 | `tests`，574 个检查单元 | `$NEXT` | v2.0.0 与更晚的构建版本之间没有差异 | [8.3.1](report/technical-report.zh-CN.md#sec-tests-corpus) | 18 min 42 s |
| EXP-4 评审用例 | RQ8、RQ10 | 15 个用例 | `tsc`、`$NEXT` | v2.0.0：7 个错误；更晚的构建版本：0 个（表 22） | [8.4.1](report/technical-report.zh-CN.md#sec-review) | 25 min 9 s |
| EXP-5 探测用例 | RQ10 | 12 个探测用例 | `$NEXT` | 错误数为 9、6 和 2（表 22） | [8.4.2](report/technical-report.zh-CN.md#sec-probes) | 49 s |
| EXP-6 字段与推断类型 | RQ10 | 71 个程序 | `$NEXT` | 表 22 | [8.4.3](report/technical-report.zh-CN.md#sec-later-results) | 6 min 58 s |
| EXP-7 元组剩余参数的形式（D1） | RQ10 | 18 种形式 | `$NEXT` | 与 v2.0.0 相同 | [10.2.1](report/technical-report.zh-CN.md#sec-d1) | 30 s |
| EXP-8 省略的参数（D3） | RQ10 | [`void-omission`](experiments/datasets/void-omission) | 三种编译器 | 在泛型调用处不能省略 | [10.2.3](report/technical-report.zh-CN.md#sec-d3) | 14 s |
| EXP-9 界限的设计 | RQ8、RQ10 | 14 个程序 | 四个提交 | 表 24 | [8.7.2](report/technical-report.zh-CN.md#sec-budget-results) | 10 s |
| EXP-10 原型修正 | RQ10 | 针对 D1 至 D3 的补丁 | 加补丁的 v2.0.0 | 三者并用时召回率为 0.951；按设计有 11 个现有测试失败 | [10.2.4](report/technical-report.zh-CN.md#sec-combined) | 10 min 32 s |
| EXP-11 解析器后端（实验 J） | RQ8 | 两条规则的测试 | `fc90becff` | 通过 458、454 和 454 个 | [8.3.2](report/technical-report.zh-CN.md#sec-exp-backends) | 1 min 41 s |
| EXP-12 性能与内存（实验 A 至 I、K） | RQ9 | 合成场景，248 个源文件 | 截至 v2.0.0 | 表 38 至表 42；时间取决于机器 | [8.5](report/technical-report.zh-CN.md#sec-experiments)、[8.6](report/technical-report.zh-CN.md#sec-exp-memory) | 2 h 51 min |
| EXP-13 更晚的构建版本的代价 | RQ9 | 14 个程序 | `bd0fe74d3` 及更晚的构建版本 | 表 25；时间取决于机器 | [8.7.3](report/technical-report.zh-CN.md#sec-later-cost) | 空闲的机器上 1 min 21 s |
| EXP-14 含有大量成员的类 | RQ9、RQ10 | 129 个程序，1,200 个随机类 | `bd0fe74d3` 及更晚的构建版本 | 表 26 至表 28；判定和类型数是确定性的，时间取决于机器 | [8.7.4](report/technical-report.zh-CN.md#sec-many-members) | 空闲的机器上 5 min 15 s |

运行时间来自在同时承担其他负载的机器上进行的验证运行；空闲的机器所需时间更短。`$NEXT` 的运行时间包含共享上限和选择性上限这两个构建版本，EXP-13 的运行时间包含全部四个上限变体；EXP-14 只以已公开的构建版本计时。按成员上限可以作为 `cbd1deb0a` 构建。另外三个本地构建版本的源代码未公开，因此无法重复构建（[第 11.4 节](report/technical-report.zh-CN.md#sec-threats-reproducibility)）。[REPRODUCIBILITY.md](REPRODUCIBILITY.md) 说明当时的负载，并包含本报告早期版本中各实验的命令。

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

最后的命令生成摘要，并把重新运行的结果与已记录的结果进行比较，其中 `<recorded>` 是本仓库未经更改的副本。比较时忽略持续时间和堆栈跟踪：

```bash
python3 $S/summarize-correctness.py results/raw/correctness/cases.json results/processed/correctness-matrix.csv results/summaries/correctness.md
python3 $S/summarize-subsequent-revisions.py
python3 $S/summarize-many-members.py
python3 scripts/compare-results.py <recorded>/results/raw results/raw
```

<a id="datasets"></a>

## 数据集

| 数据集 | 规模 | 位置 |
| --- | --- | --- |
| 人工构造用例集 | 97 个用例，93 个已判定，4 个有歧义 | [`correctness-cases.mts`](experiments/regression/correctness-cases.mts) |
| 真实代码语料 | 223 个文件中的 1,377 处，1,374 处已判定，3 处有歧义 | [`realworld-occurrences.csv`](results/processed/realworld-occurrences.csv) |
| 参考分类 | 27 个接收声明，附规则与理由 | [`realworld-classification.json`](experiments/datasets/realworld-classification.json) |
| 编译器见证程序 | 支持该分类的程序 | [`realworld-witnesses.json`](experiments/datasets/realworld-witnesses.json) |
| 评审用例与探测用例 | 15 个和 12 个程序 | [`review-symptoms.mts`](experiments/scripts/review-symptoms.mts)、[`post-review-probes.mts`](experiments/scripts/post-review-probes.mts) |
| 字段与推断类型 | 36 个字段、17 个有限类型和 10 个无限类型、8 个含有大量字段的类 | [`subsequent-revisions.mts`](experiments/scripts/subsequent-revisions.mts)、[`field-shapes.json`](experiments/regression/field-shapes.json) |
| 含有大量成员的类 | 78 个位于上限附近的程序，13 个类型总数在 5,000 左右的程序，32 个对抗性程序和 4 个普通程序，2 个以两种顺序书写的程序，1,200 个随机类 | [`many-members.mts`](experiments/scripts/many-members.mts) |

**来源与收集。** 人工构造用例来自议题 #8113 及其讨论、更早的议题、该规则的文档与测试，以及该分析的边界情形。真实代码语料由 typescript-eslint 的源文件（4 处）、TypeScript 的库声明与 `@types/node`（346 处），以及 11 个已安装软件包的声明文件（1,027 处）构成。

**纳入与排除。** 这些文件中的每个 `void` 类型实参和类型参数的每个 `void` 默认值均被纳入。该规则自身测试中的代码片段作为另一语料进行检查，但不属于这 1,377 处，因为它们没有自己的分类。

**标注。** 这 1,377 处由 27 个声明接收。作者对每个声明进行人工分类，并记录所适用的规则和理由。对于依赖参数规则或依赖不存在有意义使用的分类，有经编译器检查的程序作为支持。

**参考语义。** 由议题 #8113 导出的八条规则 R1 至 R8 定义预期判定（[第 4.3 节](report/technical-report.zh-CN.md#sec-reference)）。若这些规则不能判定某个观测，则该观测*有歧义*；此类观测单独报告，不计入统计。

**格式。** 用例为 TypeScript 对象，包含标识符、程序、预期的报告数和规则。各处出现以数据行表示，包含文件、位置、接收声明、预期判定以及每个构建版本的结果。[附录 C](report/technical-report.zh-CN.md#app-datasets) 描述其构建方式。

**局限。** 用例的选取和声明的分类均由一人完成。语料包含声明文件和一个项目的源文件，不包含应用代码。`Promise` 占其中各处出现的 70 %。

**可用性与许可。** 这些数据集是本仓库的一部分，采用 MIT 许可证。本仓库不再分发第三方软件包；脚本从已安装的检出目录中读取它们。[LICENSES.md](LICENSES.md) 列出所包含的第三方材料。

<a id="repository-structure"></a>

## 仓库结构

| 路径 | 内容 |
| --- | --- |
| [`report`](report) | 三种语言的报告（PDF 与 Markdown）、LaTeX 源文件和 `build.sh` |
| [`figures`](figures) | 三种语言的插图，以及由结果绘制插图的脚本 |
| [`experiments/scripts`](experiments/scripts) | 用于生成构建版本、运行实验和汇总结果的脚本 |
| [`experiments/regression`](experiments/regression) | 人工构造用例集、类字段、原型修正的补丁 |
| [`experiments/datasets`](experiments/datasets) | 参考分类、编译器见证程序、该规则的测试文件 |
| [`experiments/benchmarks`](experiments/benchmarks) | 合成场景的生成器 |
| [`results`](results) | 原始结果、处理后的表格、摘要 |
| [`evidence`](evidence) | 保存的 GitHub 响应、持续集成日志、实现历史、验证记录 |
| [`references`](references) | 所引文献的元数据、所引网页的访问记录 |
| [`scripts`](scripts) | 报告表格、代码摘录和 Markdown 版本的生成器；仓库检查 |

`SHA256SUMS` 包含其他每个文件的校验和。

<a id="limitations"></a>

## 局限性与有效性威胁

- **内部有效性。** 测量期间该机器上运行着其他程序，且处理器发生降频。因此，只比较同一次运行中各构建版本的时间。更晚的构建版本的代价已在空闲的机器上重复测量：EXP-13 首次运行的时间为重复测量的 1.7 至 10.6 倍。修正、用例和评估出自同一作者（[第 11.1 节](report/technical-report.zh-CN.md#sec-threats-internal)）。
- **外部有效性。** 真实代码语料来自一个项目及其依赖项，不包含应用代码。其中没有任何一处执行到所修正的代码。这些结果不能用于估计其他项目上的精确率或召回率（[第 11.2 节](report/technical-report.zh-CN.md#sec-threats-external)）。
- **构念有效性。** 参考语义是作者对议题 #8113 的解读。若维护者作出不同的决定，各项计数会随之改变。声明由一名标注者分类，没有第二名评判者（[第 11.3 节](report/technical-report.zh-CN.md#sec-threats-construct)）。
- **可复现性。** 对于固定的提交和依赖项版本，判定是确定性的。时间则不然，而且发生栈溢出的位置取决于 Node.js 及其栈大小。三个本地变体和被否决的设计的源代码未公开，因此其所记录的结果无法复现。为按成员上限记录的判定已用公开提交 `cbd1deb0a` 重复得到（[第 11.4 节](report/technical-report.zh-CN.md#sec-threats-reproducibility)）。
- **实现。** 该分析评判声明，而不对其进行实例化。它会漏掉取决于实例化、取决于一个成员中同一声明的 50 个以上类型、取决于一个类中的 5,000 个以上类型，或取决于缺陷 D1 和 D3 的无效用法（[第 10.6 节](report/technical-report.zh-CN.md#sec-pr-remaining)和[第 12.2 节](report/technical-report.zh-CN.md#sec-limits-declaration)）。

<a id="upstream-contribution"></a>

## 上游贡献

2026-12-25 08:54:56 UTC 查看到的状态（[保存的响应](evidence/github/raw/head-cbd1deb0a-2026-12-25)）：议题 [#8113](https://github.com/typescript-eslint/typescript-eslint/issues/8113) 处于开放状态。拉取请求 [#13433](https://github.com/typescript-eslint/typescript-eslint/pull/13433) 处于开放状态，需要评审，尚未合并。该项目的一名成员为其添加了 *DO NOT MERGE* 和 *breaking change* 标签。在其最新提交 `cbd1deb0a` 上，全部 34 项检查均通过。

| 阶段 | 参考 | 状态 |
| --- | --- | --- |
| 原始提议 | 议题 #8113 | 开放；由 typescript-eslint 的维护者和贡献者撰写 |
| 已提交并受评审的实现 | `7e62194e0`（v2.0.0） | 由贡献者 [@hoanle0126](https://github.com/hoanle0126) 于 2026-12-20 评审，含四条评论 |
| 拉取请求中的后续修订 | `bd0fe74d3` 至 `cbd1deb0a`（所提交的候选版本） | 已公开；尚无评审者回应 |
| 本地实验 | 共享上限（`6a02639a7`）、选择性上限（`46521b69b`）、选择性按成员上限（`3b4194e56`）、十种被否决的设计 | 未公开，也未提出；作为供研究之用的备选方案保留，此处仅记录其结果 |
| 所提交的候选版本的最初提交 | 按成员上限（`a30589dd9`） | 未公开；源代码树与 `cbd1deb0a` 相同（[记录](evidence/implementation/submitted-candidate.json)） |
| 原型修正 | 针对 D1 至 D3 的补丁 | 实验，未提出；[补丁](experiments/regression) |
| 已接受或已合并的更改 | 无 | 无 |

该评审报告了五个缺陷，即 RV1 至 RV5。作者已对其作出修正，并将四个评审讨论串标记为已解决；评审者尚未确认这些修正。

| 发现 | v2.0.0 中的缺陷 | 在 `cbd1deb0a` 处的状态 |
| --- | --- | --- |
| RV1 | `no-unnecessary-type-arguments` 的自动修复移除 `typeof import()` 所必需的类型实参 | 已修正 |
| RV2（即 D2） | 若类声明了构造函数，则不检查 `new` 的类型实参 | 已修正；由变量持有的类表达式仍未检查 |
| RV3 | 对保存函数的类字段的误报 | 已修正 |
| RV4 | 判定取决于成员的顺序 | 已修正 |
| RV5 | 递归推断类型导致栈溢出 | 以预算修正，由此引入漏报 |
| D1 | 必需的元组剩余参数被视为可选参数 | **未解决** |
| D3 | 参数规则也适用于泛型调用，而 TypeScript 在此处不允许省略 | **未解决** |

超出上限的已知漏报同样存在：一个成员中同一声明的类型超过 50 个，以及一个类中的类型超过 5,000 个，后者由 `cbd1deb0a` 引入。若许多成员共享同一大型类型，这些上限并不限制时间；也没有证据表明在真实代码中有所改进（[第 10.6 节](report/technical-report.zh-CN.md#sec-pr-remaining)和[第 12.2 节](report/technical-report.zh-CN.md#sec-limits-declaration)）。

基线规则、该提议以及许多想法是 typescript-eslint 维护者和贡献者的工作（[第 1.4 节](report/technical-report.zh-CN.md#sec-attribution)）。作者的贡献是该拉取请求中的实现、参考语义、实验和分析。该实现、实验和报告是在作者的指导与审查下，使用 AI 辅助工具开发的。

<a id="downloads"></a>

## 下载

| 资源 | English | 简体中文 | 繁體中文 |
| --- | --- | --- | --- |
| 技术报告 1.2.0，PDF | [PDF](report/technical-report.pdf) | [PDF](report/technical-report.zh-CN.pdf) | [PDF](report/technical-report.zh-TW.pdf) |
| 技术报告 1.2.0，在线版 | [Markdown](report/technical-report.md) | [Markdown](report/technical-report.zh-CN.md) | [Markdown](report/technical-report.zh-TW.md) |
| README | [README.md](README.md) | [README.zh-CN.md](README.zh-CN.md) | [README.zh-TW.md](README.zh-TW.md) |

| 公开发布的版本 | 文件 |
| --- | --- |
| [v1.2.0](https://github.com/samsonliu11/typescript-void-static-analysis/releases/tag/v1.2.0)，三种语言 | 报告（PDF）：[英文版，120 页](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.2.0/technical-report.pdf)、[简体中文版，120 页](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.2.0/technical-report.zh-CN.pdf)、[繁体中文版，122 页](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.2.0/technical-report.zh-TW.pdf)；[含数据与脚本的归档（ZIP）](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.2.0/typescript-void-static-analysis-v1.2.0.zip)、[归档的校验和](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.2.0/typescript-void-static-analysis-v1.2.0.zip.sha256)、[归档内各文件的校验和](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.2.0/SHA256SUMS) |
| [v1.1.0](https://github.com/samsonliu11/typescript-void-static-analysis/releases/tag/v1.1.0)，仅英文 | [报告（PDF，91 页）](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.1.0/technical-report.pdf)、[含数据与脚本的归档（ZIP）](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.1.0/typescript-void-static-analysis-v1.1.0.zip)、[校验和](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.1.0/SHA256SUMS) |

报告的版本与实现的版本不同：报告正文中的 v1.0.0 至 v2.0.0 是该代码检查规则的版本。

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

[CITATION.cff](CITATION.cff) 包含相同的数据。“技术报告”指的是文献形式：没有任何机构发布或评审过它。

<a id="license"></a>

## 许可证

[MIT](LICENSE)，[LICENSES.md](LICENSES.md) 所列的第三方材料除外。报告的版式使用北方机器人实验室（Northern Robotics Laboratory）的[技术报告模板](https://github.com/norlab-ulaval/template-technicalReport)（MIT 许可证）。这并不意味着存在隶属关系或获得其认可。
