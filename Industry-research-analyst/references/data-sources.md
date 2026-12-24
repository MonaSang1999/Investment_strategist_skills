# 数据源与取数规范（无Wind/Choice版）

目录：1 总原则 ｜ 2 官方与监管 ｜ 3 上市公司披露 ｜ 4 免费行情与财务接口 ｜ 5 指数与ETF ｜ 6 行业研究资料 ｜ 7 取数顺序与降级规则 ｜ 8 常见坑

## 1. 总原则

- 免费接口会变：函数改名、字段变化、被限流都很常见。用之前先 `python -c "import akshare as ak; help(ak.函数名)"` 确认参数，失败就换备选，不要硬重试多次。
- 财务数据以**公司披露的年报、季报**为准；接口数据只用于批量筛选和初步比较，关键公司的关键数字要回到公告核对。
- 每次取数记录：来源、接口名、获取日期、统计期间。写入临时目录的 `evidence_log.csv`（最终会复制进底稿的 evidence_log sheet）。

## 2. 官方与监管（置信度A）

| 用途 | 来源 |
|---|---|
| 宏观与行业产量、投资、消费 | 国家统计局 data.stats.gov.cn |
| 进出口 | 海关总署统计数据在线查询平台 |
| 产业政策 | 国务院、国家发改委、工信部、各行业主管部委官网；政策名称、发文机关、日期以原文为准 |
| 证券监管与披露规则 | 中国证监会、上交所、深交所、北交所、港交所 |
| 海外上市公司 | SEC EDGAR |
| 医药 | 国家药监局（NMPA）、药品审评中心（CDE）、国家医保局、国家卫健委、ClinicalTrials.gov |
| 能源与新能源 | 国家能源局、中电联 |
| 汽车 | 工信部公告目录、中汽协、乘联会 |

## 3. 上市公司披露（置信度A）

| 用途 | 来源 |
|---|---|
| A股年报、季报、公告原文 | 巨潮资讯网 cninfo.com.cn（证监会指定披露平台）、交易所官网 |
| 港股公告与财报 | 港交所披露易 hkexnews.hk |
| 美股10-K/10-Q/20-F | SEC EDGAR |
| 投资者关系记录 | 交易所互动平台、公司官网IR页面 |

主营构成、分产品收入、分地区收入、研发资本化、前五大客户、商誉等细节，只能从年报附注里取，接口通常不全。

## 4. 免费行情与财务接口

### akshare（主力，无需token）

`pip install akshare --upgrade`。以下函数名截至编写时可用，使用前核对：

| 用途 | 函数（示例） |
|---|---|
| 个股基本信息、总市值、行业 | `stock_individual_info_em(symbol="600519")` |
| 财务指标（ROE、毛利率、增速等） | `stock_financial_analysis_indicator(symbol="600519", start_year="2020")` |
| 三大报表（新浪） | `stock_financial_report_sina(stock="sh600519", symbol="利润表")`，symbol可取资产负债表、现金流量表 |
| 全市场业绩报表（某报告期） | `stock_yjbb_em(date="20250930")` |
| 个股估值历史（百度） | `stock_zh_valuation_baidu(symbol="600519", indicator="市盈率(TTM)", period="近五年")`，indicator可取市净率、市销率等 |
| 日线行情 | `stock_zh_a_hist(symbol="600519", period="daily", adjust="qfq")` |
| 东方财富行业板块及成分股 | `stock_board_industry_name_em()`、`stock_board_industry_cons_em(symbol="板块名")` |
| 中证指数成分 | `index_stock_cons_csindex(symbol="000941")` |
| 中证指数估值 | `stock_zh_index_value_csindex(symbol="H30184")` |
| 申万行业指数与估值 | `index_analysis_daily_sw(...)`、`sw_index_first_info()` 等，参数以help为准 |
| ETF列表与行情 | `fund_etf_spot_em()`、`fund_etf_hist_em(symbol="512170", period="daily")` |
| 港股、美股 | `stock_hk_hist`、`stock_us_hist`（参数以help为准） |

### baostock（备选，免费，无需token）

A股历史K线、季频财务（盈利、营运、成长、偿债、现金流）。`pip install baostock`，`bs.login()`后用 `query_profit_data`、`query_growth_data` 等。适合在akshare财务接口失效时批量补数。

### tushare（可选）

需要自行注册获取token，积分不足时很多接口不可用。有token时设环境变量 `TUSHARE_TOKEN`，不要把token写进报告或脚本。

### yfinance（美股、港股行情与简要财务）

`pip install yfinance`。港股代码形如 `0700.HK`。数据为第三方整理，口径与会计准则需核对，重要数字回到SEC或港交所文件。

## 5. 指数与ETF

- 指数编制方案、成分、权重、估值：中证指数官网 csindex.com.cn、国证指数官网、申万宏源研究（行业指数）、恒生指数公司。
- ETF基金规模、费率、跟踪指数、份额变化：交易所ETF列表、基金公司官网、天天基金网；日均成交额用 `fund_etf_hist_em` 自行计算近60日均值。
- 同一指数下有多只ETF时，比较规模、费率、成交额、跟踪误差，不要只列代码。

## 6. 行业研究资料

- 行业协会与研究机构公开报告、白皮书（中国信通院、各行业协会、SEMI、WSTS、SIA、CPIA等，视行业而定，见 `sectors/`）。
- 券商研报：用公开可得的摘要和标题判断观点方向与数据口径，**不要复制原文**。
- 咨询与市场研究公司（McKinsey、Deloitte、PwC、IQVIA、Evaluate、Frost、Grand View等）：多数全文收费，只能用公开摘要，数字作为置信度B或C，且必须交叉验证。
- 学术与技术趋势：arXiv、Google Scholar、专利检索（国家知识产权局、Google Patents）。

## 7. 取数顺序与降级规则

1. 先用网页搜索工具定位官方来源和公告（置信度最高）；
2. 批量财务/估值/行情用 `scripts/fetch_a_share.py`；
3. 市场规模和增速：优先官方和协会统计，其次券商与咨询公司公开摘要，至少找两个独立来源；
4. 接口报错：换备选接口 → 换数据源 → 直接读公告 PDF（用 `pdftotext` 或 Python 解析）→ 仍失败则标"未获取"，记入信息缺口；
5. 无法联网：进入降级模式，只写框架和分析思路，所有数字标"待核实"，不输出任何看似确定的市场规模、份额、财务数据。

## 8. 常见坑

- **报告期**：同比要用同一口径（累计值对累计值），季度数据注意是单季还是累计；
- **复权**：计算涨跌幅和历史分位时用前复权或后复权，不要用不复权价格；
- **亏损公司**：PE为负或极大值，统计行业估值时剔除并披露剔除比例；
- **币种与单位**：港股、美股公司的币种，万元/亿元换算；
- **会计准则**：A股（中国会计准则）、港股（HKFRS/IFRS）、美股（US GAAP）在研发资本化、收入确认等方面有差异，对标时要说明；
- **行业口径**：同一公司在申万、中信、东方财富板块里可能归属不同行业，以年报主营构成为准。
