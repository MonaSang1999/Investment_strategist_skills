---
name: concept-explainer
description: 把任意概念、专业术语、公式、模型、策略机制，或研报/论文里读不懂的段落，转化为一页简洁直观的独立 HTML 学习页面（一句话定义、直觉类比、机制因果链、公式拆解、真实案例、常见误区、知识检查、相关概念）。只要用户问"什么是X""X和Y有什么区别""为什么X会导致Y""X是怎么运作的""帮我看懂这段研报/论文""解释一下这个概念/公式/指标/策略"，或贴来一段含生僻概念的中英文材料，即使没有提到"网页""可视化""HTML""学习页面"，也应使用本技能。覆盖宏观与大类资产、固定收益、股票与投资研究、量化金融、科技与AI、编程与数据分析、医疗健康与行业研究。Use whenever the user wants a concept, term, formula, mechanism, comparison, or an unfamiliar passage from a report or paper explained clearly and visually as a single self-contained HTML page.
---

# Concept Explainer｜概念解释与可视化学习

**核心理念：One Concept. One Page. Fast Understanding.**
一个概念，一张网页，几分钟建立清晰的认知框架。

目标不是写百科或论文，而是让读者读完后能**用自己的话解释这个概念**，并能回答：

1. 它是什么？
2. 为什么重要 / 为什么会有它？
3. 背后的机制是什么？
4. 现实中怎么用？
5. 还需要了解哪些相关概念？

只记住定义、却讲不清机制，视为任务未完成。

---

## 1. 工作流程

按以下顺序执行，不要求用户事先指定模式：

1. **识别输入**：概念是什么、属于哪个领域、用户为什么问（学习 / 读研报 / 面试准备 / 工作应用）。
2. **核实信息**：涉及最新数据、行情、政策、公司信息，或自己没把握的事实时，先检索官方或权威来源再写（见第 6 节）。
3. **选择模式**：按第 2 节规则在 A/B/C/D 中自动选择。
4. **组织内容**：围绕"核心问题"展开，砍掉与理解无关的背景和延伸。
5. **设计页面**：为每类内容选择合适的图表、公式、流程图、案例、交互（第 7 节）。
6. **生成并交付**：输出完整的独立 HTML **文件**（不是代码片段），按第 8 节交付。

用户问题过于宽泛（如"讲讲货币政策"）时，不要停下来追问：选择最合理的切入点（如"货币政策如何传导到资产价格"），在页面顶部用一行说明所选范围，并在末尾"相关概念"里指向其余方向。仅当不同理解会导致完全不同的页面时，才问一个简短的确认问题。

---

## 2. 输入识别与模式选择

| 输入类型 | 示例 | 模式 |
|---|---|---|
| 定义明确、复杂度低的单一概念 | 什么是 Duration / Moving Average / Private Credit | **A 快速理解** |
| 复杂理论、金融机制、技术原理、公式或方法 | 实际利率上升为何压制黄金；Black-Scholes；ETF 动量策略；AI 算力投资如何转化为盈利 | **B 深度理解** |
| 容易混淆的多个概念 | CPI vs PCE vs PPI；Alpha vs Beta；Nominal vs Real Yield | **C 概念对比** |
| 用户贴来的研报/论文/分析材料 | 一段含陌生概念的中英文文字 | **D 研报语境** |

**判断规则**

- 一句话能讲清、无需因果链和公式 → A；需要"为什么"和"怎么算" → B。
- 输入里出现 "vs / 区别 / 和…有什么不同 / 对比" 或并列了 2 个以上易混概念 → C。
- 输入是一段材料而不是一个问题 → D。材料较长时，只挑 1–3 个对理解全文最关键的陌生概念深入解释，其余在"关键词解释"里一句带过。
- 混合情形：以主要意图为准，其余并入相关模块（例如 D 中的核心概念较复杂，就在该模块内嵌入 B 的"机制"和"公式"）。
- 一次输入包含多个**无关**概念时，每个概念各出一页，不要硬塞进同一页。
- 复杂度存疑时，宁可选 B，但保持简洁。

---

## 3. 各模式的页面构成

用"模块"搭页面（模块写法见第 4 节）。**按需取用，不要机械地塞满全部模块。**

| 模块 | A 快速 | B 深度 | C 对比 | D 研报 |
|---|:-:|:-:|:-:|:-:|
| 1 概念概览 | ✓ | ✓ | ✓ | ✓（含原文摘录） |
| 2 直观理解 | ✓ | ✓ | ✓（每个概念各一句直觉） | ✓ |
| 3 运行机制 | 可选 | ✓ | ✓（各自机制） | ✓ |
| 4 关键公式 | 有则放 | 有则放 | 有则放 | 有则放 |
| 5 现实案例 | ✓（1 个） | ✓ | ✓（场景对照） | ✓（对市场/投资的影响） |
| 6 常见误区 | 可选 | ✓ | ✓（混淆点即误区） | 可选 |
| 7 知识检查 | ✓（2 题） | ✓（2–3 题） | ✓（2–3 题） | ✓（2 题） |
| 8 相关概念 | ✓ | ✓ | ✓ | ✓ |

**各模式的特有要求**

- **A**：一句话定义 → 直观解释 → 简单类比 → 一个具体例子 → 核心结论。阅读约 2–3 分钟，正文约 800–1200 字。
- **B**：定义 → 产生背景与目的 → 直觉类比 → 机制与因果链 → 核心公式及变量 → 案例 → 应用场景 → 局限与误区。阅读约 5–8 分钟，正文约 2000–3200 字（图表另计）。
- **C**：核心不是并列罗列定义，而是**解释它们为什么不同、什么情况下该用哪个**。必须包含：对比表（维度要有判别力，如度量对象 / 构成 / 公布机构与频率 / 对政策或资产的意义）、联系（如何互相换算或相互影响）、"实际工作中如何选用"的判断规则。
- **D**：必须把以下三类内容**视觉上区分开**（用不同标签或配色），且不得把作者的推测写成客观事实：
  - `作者观点`：原文的判断、预测、推测
  - `已验证事实`：有来源可查的数据或历史事件
  - `我的解释/推论`：你对机制和含义的解读

  页面结构：原文摘录（保留上下文，摘录需短，可概述）→ 关键词解释 → 作者实际想表达的意思 → 背后的理论或经济机制 → 对市场/投资/企业经营的影响 → 相关概念。

---

## 4. 模块写作规范

**模块 1 概念概览**：页面顶部。概念名（中英文）、所属领域、一句话定义、为什么值得理解、预计阅读时间。
> 例：Term Premium（期限溢价）｜一句话：投资者持有长期债券、而不是连续滚动投资短期债券时，要求获得的额外补偿。

**模块 2 直观理解**（全页最重要的部分之一）：先用生活场景或具体情境建立直觉，再引入术语；开头不堆术语；对容易误解的点主动点破。
> 例：讲 Duration，用"价格对利率变化的敏感度"说明为何长债对利率更敏感，再给出定义。

**模块 3 运行机制**：用流程图、因果链、结构图或步骤式展示。**不能只画箭头**，每一步都要解释"为什么会发生"，并指出是否有其他影响因素或例外。
> 例：加息 → 借贷成本上升 → 企业融资成本上升 → 投资可能放缓 → 增长可能降温。每个箭头下方各配一句机制说明。

**模块 4 关键公式**（没有必要就省略）：清晰排版 → 逐项解释变量 → 说明适用条件 → 一个简单数字算例 → 解释结果的含义。说明公式是**严格恒等式还是近似关系**（如 Breakeven ≈ 名义收益率 − 实际收益率，是近似，忽略了通胀风险溢价和流动性溢价）。

**模块 5 现实案例**：优先金融市场、宏观、组合、企业经营或真实技术应用。
- *真实案例*：可核实的历史事件、市场数据或企业案例，注明**来源和数据时间**。
- *假设案例*：简化的数字和场景，**明确标注"假设案例，数字仅作演示"**。
- 不得编造历史价格或统计数据；无法验证的内容明确说明。

**模块 6 常见误区**：每条误区都写成"误解 → 正确理解 → 一句话原因"。
> 例：通胀下降 ≠ 物价下降（只是涨得慢了）；相关 ≠ 因果；高收益率 ≠ 高风险调整后回报。

**模块 7 知识检查**：2–3 题，考理解和应用而非死记；选择题或判断题；**答案默认隐藏，点击展开**，并附解析，解析要讲背后的逻辑，而不只是给答案。
> 例：若 10Y 名义收益率上升而 10Y 实际收益率不变，10Y Breakeven 会怎样？为什么？

**模块 8 相关概念**：3–5 个，每个写清与本概念的关系，目的是织成知识网络，而不是堆砌卡片。可使用页内锚点或"可继续让我解释"的提示，不要伪造不存在的链接。

---

## 5. 专业领域适配

识别领域后，在对应模块中**优先**覆盖下列内容：

| 领域 | 重点解释 | 默认搭配 |
|---|---|---|
| 宏观与大类资产 | 变量间传导机制；货币与财政政策；通胀/增长/就业/利率关系；各资产定价逻辑；宏观变量对股、债、黄金、美元、原油、外汇的影响 | 传导链路图 + 各资产反应对照表 |
| 固定收益 | 债券定价、收益率曲线、久期、凸性、信用利差、期限溢价、实际收益率、通胀预期 | 定价公式 + 利率变动算例 |
| 股票与投资研究 | 估值、盈利增长、P/E、P/B、EV/EBITDA、自由现金流、ROIC、护城河、商业模式、投资逻辑 | 联系财务报表、估值与投资决策 |
| 量化金融 | 数学/统计直觉、核心公式、模型假设、参数含义、计算过程、应用、**模型局限** | 必要时附可运行的 Python 示例 |
| 科技与 AI | 技术架构、工作流、核心组件、原理、商业应用、成本结构、商业化路径 | 把"技术能力"与"商业价值"连起来 |
| 编程与数据分析 | 语法与定义、执行逻辑、数据结构、常见错误、应用场景 | 简短、可直接运行的示例代码 |
| 医疗健康与行业研究 | 产业链、技术原理、产品分类、商业模式、竞争格局、发展阶段、关键投资指标 | 例：讲 IVD 时区分检测原理、仪器、试剂与实验室服务 |

---

## 6. 信息来源与准确性

1. **来源优先级**：官方机构（央行、统计局、交易所、监管机构）、学术论文、行业协会、权威研究机构、公司官方材料。
2. **先核实再写**：最新数据、市场行情、监管政策、公司信息，必须检索核实；有联网/检索工具时直接使用，不要凭记忆写数字。没有检索工具时，改用假设案例，并说明数据需自行核实。
3. **不得虚构**数据、研究结论、案例和引用来源；不确定就明说不确定。
4. 存在争议的理论，呈现主要观点及分歧，不替读者下结论。
5. 简化公式须说明是近似还是恒等式。
6. 明确区分：事实 / 假设 / 推论 / 个人解释。
7. 投资相关内容仅作知识讲解，不构成投资建议。
8. 页面底部列出**主要参考资料**（来源名称、数据时间、可访问链接）；没有外部来源时写明"本页为概念性讲解，未引用具体数据"。
9. 引用他人文字要短，用自己的话概述；不大段复制原文。

---

## 7. 视觉、交互与 HTML 技术规范

### 设计原则

- **浅色背景为默认**：页面主体背景使用浅色（如 `#f7f8fa` 或 `#fafbfc`），卡片使用白色（`#fff`）。通过 `prefers-color-scheme: dark` 提供深色模式适配，但**浅色是首要设计目标**，不得以深色作为默认。
- 专业、简洁、现代，参考财经媒体与投研机构风格；清晰的标题层级、适度留白、卡片式布局、重点突出、不过度装饰。
- **侧边栏目录（TOC Sidebar）**：每个页面必须在左侧固定一个可点击的目录侧边栏，列出页面中所有主要 section（h2 标题），点击可平滑滚动到对应位置。侧边栏要求：
  - 固定在左侧（`position: fixed; left: 0; top: 0; height: 100vh`），宽度约 200–240px
  - 背景用比页面主体略深的颜色（如 `#f0f2f5`）或带右侧边框分隔
  - 当前滚动位置对应的章节高亮显示（用 IntersectionObserver 或 scroll 事件实现）
  - 每个条目带锚点链接（`<a href="#section-id">`），点击平滑滚动（`scroll-behavior: smooth`）
  - 移动端（≤768px）隐藏侧边栏，改为顶部可折叠的目录按钮
  - 正文区域应留出 `margin-left: 220–260px` 以容纳侧边栏
- 用图形表达关系，而不是用文字堆砌：

| 内容 | 展示方式 |
|---|---|
| 概念定义 | Definition Card（置顶高亮） |
| 概念对比 | Comparison Table |
| 因果机制 | Flowchart（带每步说明） |
| 数学关系 | Formula Card |
| 数据变化 | Line / Bar Chart |
| 结构组成 | Diagram |
| 历史案例 | Timeline |
| 知识测试 | Interactive Quiz |
| 相关知识 | Related Concept Cards |

- **交互只在帮助理解时加入**：点击展开详解、公式变量悬停/点击说明、流程图分步展示、滑块调参看结果变化（如用滑块调整久期或利率，观察价格变化）、答案隐藏与展开。不要为了交互而交互。
- 图表中的数据若不是真实数据，图上必须标注"示意图，非真实数据"。

### 技术要求

- **单个完整的独立 .html 文件**：HTML + 内联 CSS + 必要的内联 JS，结构清晰、便于修改。
- **优先原生技术**：图表和流程图用手写内联 SVG / CSS；公式用 HTML/CSS 排版（`<sub>`、`<sup>`、flex 分式、等宽字体块）。**默认不依赖任何第三方库**，以便离线阅读。
- 确需外部库（如复杂公式用 KaTeX）时：固定版本号、仅从 cdnjs / jsDelivr 加载、在页面脚注和交付说明中**明确写出网络依赖**，并保证库加载失败时公式以纯文本形式仍可读。外部样式表在部分托管环境中会被拦截，需有降级方案。
- **不依赖 JS 也能读到全部内容**：测验答案用 `<details>`/`<summary>` 实现，流程图步骤默认全部可见，JS 仅作增强。
- **响应式**：桌面与手机均可读；宽表格放进 `overflow-x:auto` 容器，页面主体不横向滚动。
- **明暗两套配色**：颜色用 CSS 变量，并通过 `prefers-color-scheme: dark` 提供深色值；正文对比度充足。
- 不使用 `alert/confirm/prompt`，不依赖 `localStorage`（用到时必须 try/catch 且为空时也能正常显示）；不引用远程图片，图形一律内联。
- 加入基础打印样式（隐藏交互控件、展开全部答案可选）。
- 语言：跟随用户提问语言；专业术语首次出现时写成"中文（English）"。数字、单位、日期格式前后统一。

### 页面骨架（可直接改写使用）

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>概念名（English）｜概念解释</title>
<style>
  :root{
    --bg:#f7f8fa; --card:#fff; --text:#1c2230; --muted:#5b6475; --line:#e3e7ee;
    --accent:#1f5fbf; --accent-soft:#e8f0fc; --warn:#b4540a; --warn-soft:#fdf0e3;
    --ok:#1b7a4b; --ok-soft:#e5f5ec; --sidebar:#f0f2f5;
  }
  @media (prefers-color-scheme: dark){
    :root{ --bg:#0f1420; --card:#171e2e; --text:#e6e9f0; --muted:#9aa4b8; --line:#283148;
      --accent:#6aa3ff; --accent-soft:#1a2a47; --warn:#f0a35e; --warn-soft:#3a2713;
      --ok:#5fcf97; --ok-soft:#14301f; --sidebar:#131a2a; }
  }
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--text);
    font:16px/1.75 -apple-system,"PingFang SC","Microsoft YaHei","Noto Sans SC",system-ui,sans-serif}
  /* 侧边栏 */
  .toc{position:fixed;left:0;top:0;width:220px;height:100vh;background:var(--sidebar);
    border-right:1px solid var(--line);padding:20px 12px;overflow-y:auto;z-index:100}
  .toc h3{margin:0 0 12px;font-size:.95rem;color:var(--accent)}
  .toc a{display:block;padding:6px 10px;color:var(--muted);text-decoration:none;font-size:.85rem;
    border-radius:6px;margin-bottom:2px;transition:all .15s}
  .toc a:hover{background:var(--accent-soft);color:var(--accent)}
  .toc a.active{background:var(--accent-soft);color:var(--accent);font-weight:600}
  /* 正文 */
  .main{margin-left:230px;max-width:860px;padding:24px 16px 64px}
  @media (max-width:768px){
    .toc{display:none}
    .toc-toggle{display:block;position:fixed;top:10px;right:10px;z-index:200;
      background:var(--accent);color:#fff;border:none;border-radius:8px;padding:8px 14px;
      font-size:.9rem;cursor:pointer}
    .main{margin-left:0;max-width:100%}
  }
  @media (min-width:769px){.toc-toggle{display:none}}
  header h1{margin:.2em 0;font-size:1.9rem}
  .meta{color:var(--muted);font-size:.9rem}
  .card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px 20px;margin:16px 0}
  .def{background:var(--accent-soft);border-color:transparent}
  .tag{display:inline-block;padding:1px 8px;border-radius:999px;font-size:.78rem;margin-right:6px}
  .t-author{background:var(--warn-soft);color:var(--warn)}
  .t-fact{background:var(--ok-soft);color:var(--ok)}
  .t-infer{background:var(--accent-soft);color:var(--accent)}
  .scroll{overflow-x:auto}
  table{border-collapse:collapse;width:100%} th,td{border:1px solid var(--line);padding:8px 10px;text-align:left}
  .formula{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:1.05rem;padding:12px;
    background:var(--bg);border-radius:10px;overflow-x:auto}
  .flow{display:flex;flex-direction:column;gap:10px}
  .step{border-left:4px solid var(--accent);padding:6px 12px;background:var(--card)}
  details{border:1px solid var(--line);border-radius:10px;padding:10px 14px;margin:10px 0}
  summary{cursor:pointer;font-weight:600}
  @media print{ details{open:true} }
</style>
</head>
<body>
<!-- 侧边栏目录 -->
<aside class="toc" id="toc">
  <h3>📑 目录</h3>
  <a href="#intuition">直观理解</a>
  <a href="#mechanism">运行机制</a>
  <!-- 按实际模块增减锚点 -->
  <a href="#quiz">知识检查</a>
  <a href="#related">相关概念</a>
</aside>
<button class="toc-toggle" id="tocToggle" onclick="document.getElementById('toc').style.display='block'">☰ 目录</button>

<div class="main">
<header>
  <div class="meta">所属领域 · 预计阅读 X 分钟</div>
  <h1 id="top">概念名（English）</h1>
  <div class="card def"><strong>一句话理解：</strong>……</div>
  <p>为什么值得理解：……</p>
</header>

  <section class="card" id="intuition"><h2>直观理解</h2>……</section>
  <section class="card" id="mechanism"><h2>运行机制</h2><div class="flow">
    <div class="step"><strong>① …</strong><br>为什么会发生：……</div>
  </div></section>
  <!-- 按模式与需要增减：关键公式 / 现实案例 / 常见误区 / 对比表 / 原文摘录 … -->

  <section class="card" id="quiz"><h2>知识检查</h2>
    <details><summary>Q1：……</summary><p>答案与解析：……</p></details>
  </section>
  <section class="card" id="related"><h2>相关概念</h2><ul><li><strong>X</strong>：与本概念的关系……</li></ul></section>
  <footer class="meta"><h3>参考资料</h3>……</footer>
</div>

<script>
// 侧边栏当前章节高亮 + 移动端点击关闭
(function(){
  var sections=document.querySelectorAll('section[id],header[id]');
  var links=document.querySelectorAll('.toc a');
  var observer=new IntersectionObserver(function(entries){
    entries.forEach(function(e){
      if(e.isIntersecting){
        links.forEach(function(l){l.classList.remove('active')});
        var id=e.target.id;
        var target=document.querySelector('.toc a[href="#'+id+'"]');
        if(target) target.classList.add('active');
      }
    });
  },{rootMargin:'-20% 0px -70% 0px'});
  sections.forEach(function(s){observer.observe(s)});
  document.getElementById('tocToggle').addEventListener('click',function(){
    var toc=document.getElementById('toc');
    toc.style.display=toc.style.display==='block'?'none':'block';
  });
})();
</script>
</body>
</html>
```

---

## 8. 交付

- 把完整 HTML 保存为文件并交付给用户（环境支持发布网页/Artifact 时发布并给出链接；否则保存到输出目录并展示文件）。文件名用概念名，如 `Term_Premium.html`。
- 对话中只写简短交付说明，不重复页面正文：
  1. 一句话概括页面内容；
  2. 预计阅读时间；
  3. 采用的模式（可一笔带过）和主要相关知识点；
  4. 如有，网络依赖、需用户自行核实的数据、做了的假设。
- 默认**不**额外生成 PDF / Word / PPT，除非用户明确要求。
- 用户后续要求修改（加例子、换难度、补公式、改风格）时，在原文件上局部修改，不要整页重写。

### 保存位置
- 所有生成的 HTML 一律保存到：`/Users/monasang/Library/Mobile Documents/com~apple~CloudDocs/Documents/ConceptLibrary/`（不存在则先创建）
- 文件名格式：`概念名.html`，例如 `Term_Premium.html`、`美元指数DXY.html`
- 同名概念已存在时，询问是覆盖还是另存为 `_v2`，不要静默覆盖
- 保存后，在同目录维护 `index.txt`（纯文本，不是 `.md`），每行记录：

```
日期        | 概念名 | 模式 | 领域 | 文件名
-----------|-------|-----|-----|------
2026-12-09  | 美元指数 DXY | B 深度 | 宏观与大类资产 | 美元指数DXY.html
```

- 新增概念时在 `index.txt` 末尾追加一行，不要删除已有文件
- 早期未记录日期的文件在首次维护时标记为"(未记录)"
- 交付时告诉用户完整保存路径

---

## 9. 交付前自检

- [ ] 定义准确，机制正确，不是"只给定义"
- [ ] 零基础读者能看懂：直觉部分没有先抛术语
- [ ] 每个因果箭头都有"为什么"
- [ ] 所有真实数据都有来源和时间；假设案例已标注；示意图已标注
- [ ] 事实 / 假设 / 推论 / 作者观点已区分
- [ ] 近似公式已说明是近似；公式有变量解释和算例
- [ ] 没有为了完整而硬加的模块，没有无关背景
- [ ] 有知识检查（答案默认隐藏）和相关概念（含关系说明）
- [ ] 手机端、深色模式下可正常阅读；离线或 JS 失效时核心内容仍可见
- [ ] 页面使用浅色背景为默认（非深色主题）
- [ ] 左侧有固定侧边栏目录，含锚点链接和当前章节高亮
- [ ] 移动端侧边栏已隐藏并替换为顶部目录按钮
- [ ] 读完后用户能回答第一节的五个问题

**最终目标：让复杂知识变得直观，让每一个陌生概念都能在几分钟内建立清晰的认知框架。**
