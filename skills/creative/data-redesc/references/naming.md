# 命名

字段英文名、字段中文名、指标英文名与中文名、表名的规则。

**项目词根表优先。** 用户提供的或仓库中已有的词根表、命名规范是唯一词源，本文件只补它没覆盖的部分。项目没有词根表时用第7节的起步词根；表外的新词记入待确认，写作 `[NEW_ROOT 中文=建议词根]`。

## 1. 格式

- 全小写英文字母、数字和下划线，字母开头，符合 `^[a-z][a-z0-9]*(_[a-z0-9]+)*$`。
- 拆开后的每一段都是词根、类型后缀、周期后缀或对比后缀。
- 不超过30个字符；超长时换用更短的词根，每一层含义都保留。
- 用英文词根的单数形式。
- SQL 保留字（date、time、order、user、group、desc、comment、type、status、level、value）前面加上对象词根后使用：`flt_dt`、`ord_no`、`tkt_status`。

## 2. 字段英文名的结构

### 描述类字段

标识、编码、号码、名称、分类、状态、日期时间等描述对象的字段：

```
[角色词_]对象词根[_属性词根]_类型后缀
```

角色词回答“是哪一个对象”，放在对象词根前：

| 字段 | 拆解 |
| --- | --- |
| `dep_airport_code` | dep（出发）＋airport（机场）＋code |
| `sched_dep_time` | sched（计划）＋dep（离港）＋time |
| `oper_carrier_code` | oper（实际承运）＋carrier（航空公司）＋code |
| `sched_dep_utc_time` | sched＋dep＋utc（属性：时区）＋time |
| `acft_reg_no` | acft（飞机）＋reg（注册）＋no |

### 度量类字段

金额、计数、数量、比率、时长、距离等可计算的字段：

```
[聚合词_]业务过程或对象[_度量对象]_类型后缀[_业务限定][_统计周期][_对比后缀]
```

- 前半段 `业务过程[_度量对象]_类型后缀` 就是原子指标：`iss_amt`（出票金额）、`flown_pax_cnt`（承运人次）。同一原子指标派生出的字段在字段列表里排在一起。
- 业务限定回答“统计哪一部分”，放在原子指标之后。多个限定按 渠道→航线区域→舱等→其他 的顺序：`iss_amt_direct_intl_7d`。
- 求和是默认聚合，不加词根；平均、最大、最小加在最前：`avg_fare_amt`、`max_dep_delay_min`。
- 行业标准度量缩写自带单位，直接作度量名，不加类型后缀：`ask`、`rpk`、`atk`、`rtk`、`rask`、`cask`、`yield`。
- 汇总表的表名已含统计周期且全表只有这一个周期时，字段名省略周期：`dws_rev_route_1d` 里写 `pax_rev_amt`。同一张表含多个周期时，每个字段都带周期。

### 布尔字段

`is_` 加判断内容，“有没有”类用 `has_`。用肯定式，1 表示条件成立：`is_cnl`（是否取消）、`has_ancil`（是否购买辅营产品）。

### 分区字段与技术字段

- 分区字段沿用平台约定，全仓统一一个名字（如 `dt` 或 `ds`），表示数据所属的业务日期。
- 技术字段固定为：`etl_time`（加工时间）、`crt_time`（源系统创建时间）、`upd_time`（源系统更新时间）、`is_del`（是否已删除）；拉链表用 `start_dt`、`end_dt`。

## 3. 后缀

### 类型后缀

后缀决定字段的数据类型和描述模板（模板见 [字段描述](field.md)）。

| 后缀 | 含义 | 数据类型 | 例 |
| --- | --- | --- | --- |
| `_id` | 系统生成的唯一标识，无业务含义 | bigint、string | `pax_id` |
| `_code` | 有编码规则、可读的业务编码 | string | `dep_airport_code`（PEK） |
| `_no` | 单据、证件、航班等号码 | string | `tkt_no`、`flt_no` |
| `_name` | 名称 | string | `route_name` |
| `_type` | 稳定的分类 | string | `chnl_type` |
| `_status` | 随流程变化的状态 | string | `tkt_status` |
| `_lvl` | 等级 | string | `mbr_lvl` |
| `is_`、`has_` | 布尔（前缀） | tinyint、boolean | `is_intl` |
| `_dt` | 日期 | date、string（yyyy-MM-dd） | `flt_dt` |
| `_time` | 时间点，精确到秒 | datetime | `act_dep_time` |
| `_amt` | 金额 | decimal(18,2) | `iss_amt` |
| `_cnt` | 计数，不去重：次数、人次、张数、班次 | bigint | `flown_pax_cnt` |
| `_dcnt` | 去重计数：人数、户数 | bigint | `flown_pax_dcnt` |
| `_qty` | 有计量单位的数量：座位数、件数 | bigint、decimal | `seat_qty` |
| `_rate` | 比率，存0–1的小数 | decimal(10,4) | `lf_rate` |
| `_pct` | 百分数，存0–100，仅源数据已是百分数时用 | decimal(10,2) | `disc_pct` |
| `_min`、`_hr` | 时长，后缀即单位（分钟、小时） | int、decimal | `dep_delay_min` |
| `_km` | 距离，单位公里 | decimal | `seg_dist_km` |
| `_kg` | 重量，单位千克 | decimal | `bag_wt_kg` |
| `_desc` | 文本说明 | string | `cnl_rsn_desc` |

### 统计周期后缀

| 后缀 | 含义 | 中文名写法 |
| --- | --- | --- |
| `1d` | 统计日当日 | 当日 |
| `7d`、`30d`、`nd` | 统计日及之前n-1日，共n个自然日 | 近7日、近30日 |
| `cw`、`cm`、`cq`、`cy` | 统计日所在的自然周、月、季、年 | 当周、当月、当季、当年 |
| `mtd`、`ytd` | 月初、年初至统计日 | 本月至今、本年至今 |
| `td` | 历史至统计日累计 | 历史至今 |
| `1h` | 近1小时 | 近1小时 |

### 对比后缀

放在名称最后：

| 后缀 | 含义 | 单位 |
| --- | --- | --- |
| `_yoy` | 同比增长率：与去年同期比 | 比率 |
| `_pop` | 环比增长率：与上一个相邻、等长的周期比 | 比率 |
| `_yoy_diff`、`_pop_diff` | 同比、环比增减值 | 同原指标；原指标是比率时为百分点 |
| `_shr` | 占比：占上一级总量的比例 | 比率 |

## 4. 字段中文名

中文名与英文名逐段对应：角色词＋对象＋属性＋类型。

| 英文段 | 中文写法 | 例 |
| --- | --- | --- |
| `_id` | ID | 旅客ID |
| `_code` | 代码 | 出发机场代码 |
| `_no` | 号 | 客票号、航班号 |
| `_name` | 名称 | 航线名称 |
| `_type`、`_status`、`_lvl` | 类型、状态、等级 | 渠道类型、客票状态 |
| `is_`、`has_` | 是否…… | 是否国际航线 |
| `_dt`、`_time` | 日期、时间 | 航班日期、计划离港时间 |
| `_amt` | 金额，或业务上的固定叫法 | 出票金额、票面价 |
| `_cnt` | 按计数对象选量词 | 出票张数、承运人次、执行班次 |
| `_dcnt` | 人数、户数 | 承运旅客人数 |
| `_rate`、`_pct` | 率 | 客座率、折扣率 |
| `_min`、`_km`、`_kg` | 时长、距离、重量 | 离港延误时长、航段距离 |

- 描述类字段的中文名是名词短语，不超过12个字。
- 单位写在字段描述的“单位：”里，中文名只写含义：“离港延误时长”，单位“分钟”放进描述。
- 中文名直接用业务名词：出票金额、是否国际航线。
- 用标准术语（以项目术语表为准，没有时见 [业务术语](term.md)）；同一含义的字段在所有表里同名，名称不同就意味着口径不同。

## 5. 指标命名

| 类型 | 英文名 | 中文名 |
| --- | --- | --- |
| 原子指标 | `业务过程[_度量对象]_类型后缀` | 业务过程＋度量 |
| 派生指标 | `原子指标[_业务限定]_统计周期` | 周期＋限定＋原子指标 |
| 复合指标 | `复合词根_类型后缀[_业务限定]_统计周期` | 周期＋限定＋指标名 |
| 对比指标 | `原指标_对比后缀` | 原指标＋对比方式 |

| 英文名 | 中文名 | 类型 |
| --- | --- | --- |
| `iss_amt` | 出票金额 | 原子 |
| `iss_tkt_cnt` | 出票张数 | 原子 |
| `rfd_tkt_cnt` | 退票张数 | 原子 |
| `flown_pax_cnt` | 承运人次 | 原子 |
| `flown_pax_dcnt` | 承运旅客人数 | 原子 |
| `pax_rev_amt` | 客运收入 | 原子 |
| `iss_amt_direct_7d` | 近7日直销出票金额 | 派生 |
| `iss_amt_indir_intl_cm` | 当月分销国际航线出票金额 | 派生 |
| `flown_pax_cnt_dom_1d` | 当日国内航线承运人次 | 派生 |
| `flown_pax_dcnt_ytd` | 本年至今承运旅客人数 | 派生 |
| `lf_rate_intl_cm` | 当月国际航线客座率 | 复合 |
| `otp_rate_7d` | 近7日航班正常率 | 复合 |
| `rfd_rate_30d` | 近30日退票率 | 复合 |
| `avg_fare_amt_eco_cm` | 当月经济舱平均票价 | 复合 |
| `iss_amt_cm_yoy` | 当月出票金额同比增长率 | 对比 |
| `lf_rate_cm_yoy_diff` | 当月客座率同比增减百分点 | 对比 |
| `iss_amt_direct_cm_shr` | 当月直销出票金额占比 | 对比 |

## 6. 表命名

| 层 | 格式 | 例 | 中文名 |
| --- | --- | --- | --- |
| ODS | `ods_{源系统}_{源表}_{存储}` | `ods_ibe_ord_di` | 官网订单增量表 |
| DWD | `dwd_{数据域}_{业务过程}[_{粒度}]_{存储}` | `dwd_trd_iss_seg_di` | 出票航段明细表 |
| DWS | `dws_{数据域}_{统计粒度}_{统计周期}` | `dws_rev_route_1d` | 航线日汇总表 |
| DIM | `dim_{维度}[_zip]` | `dim_route`、`dim_mbr_zip` | 航线维表、会员拉链维表 |
| ADS | `ads_{数据域}_{应用主题}_{统计周期}` | `ads_rev_route_rank_1d` | 航线收入排名日表 |
| 临时 | `tmp_{目标表}_{序号}` | `tmp_dws_rev_route_1d_01` | — |

存储后缀：`di` 日增量，`df` 日全量，`hi` 小时增量，`zip` 拉链。

数据域：`trd` 交易（订座、出票、退改、支付），`flt` 航班（计划、执行、正常），`rev` 收益（运力、运量、收入），`mbr` 会员，`ancil` 辅营，`pub` 公共。

表中文名：{对象或业务过程}＋{明细表、汇总表、维表}，汇总表写出粒度和周期：出票航段明细表、航线日汇总表、航线维表。

## 7. 起步词根

项目没有词根表时使用。

### 对象

| 中文 | 词根 | 英文 | 备注 |
| --- | --- | --- | --- |
| 旅客 | `pax` | passenger | |
| 会员 | `mbr` | member | 常旅客会员 |
| 客票 | `tkt` | ticket | |
| 票联 | `cpn` | flight coupon | 航司语境中 coupon 指票联；优惠券用 `vchr` |
| 订座记录 | `pnr` | passenger name record | |
| 订单 | `ord` | order | order 是保留字 |
| 航班 | `flt` | flight | |
| 航节 | `leg` | flight leg | 一次起飞到落地 |
| 航段 | `seg` | segment | 旅客在同一航班号上从登机到下机 |
| 航线 | `route` | route | `rt` 已表示往返 |
| 机场 | `airport` | airport | |
| 城市 | `city` | city | |
| 国家 | `cntry` | country | |
| 航空公司 | `carrier` | carrier | |
| 飞机 | `acft` | aircraft | 机型 `acft_type`，注册号 `acft_reg` |
| 舱等 | `cabin` | cabin class | F、C、W、Y |
| 舱位 | `bkg_cls` | booking class | Y、B、M……；舱位不用 `cabin` |
| 渠道 | `chnl` | channel | |
| 代理人 | `agt` | agent | |
| 座位 | `seat` | seat | |
| 行李 | `bag` | baggage | |
| 辅营产品 | `ancil` | ancillary | |
| 优惠券 | `vchr` | voucher | |
| 积分 | `pts` | points | |
| 证件 | `cert` | certificate | 证件号码 `cert_no`；`id` 只作类型后缀 |

### 业务过程

| 中文 | 词根 | 英文 | 备注 |
| --- | --- | --- | --- |
| 订座 | `bkg` | booking | |
| 出票 | `iss` | issue | `tkt` 表示客票，出票用 `iss` |
| 支付 | `pay` | payment | |
| 退票 | `rfd` | refund | |
| 改签 | `chg` | change | |
| 值机 | `ckin` | check-in | |
| 登机 | `brd` | boarding | |
| 承运（已乘机） | `flown` | flown | |
| 执行（航班） | `exec` | executed | |
| 离港 | `dep` | departure | 撤轮挡；也作角色词“出发” |
| 到港 | `arr` | arrival | 也作角色词“到达” |
| 起飞 | `tkof` | takeoff | 离地，晚于离港 |
| 取消 | `cnl` | cancel | |
| 延误 | `delay` | delay | |

### 度量对象与属性

| 中文 | 词根 | 英文 | 备注 |
| --- | --- | --- | --- |
| 票价 | `fare` | fare | |
| 税费 | `tax` | tax | |
| 燃油附加费 | `yq` | fuel surcharge（YQ/YR） | |
| 手续费 | `fee` | fee | |
| 代理费 | `comm` | commission | |
| 收入 | `rev` | revenue | |
| 成本 | `cost` | cost | |
| 净额 | `net` | net | |
| 距离 | `dist` | distance | 分销用 `indir` |
| 重量 | `wt` | weight | |
| 折扣 | `disc` | discount | |
| 原因 | `rsn` | reason | |
| 注册 | `reg` | registration | 地区用 `rgn` |

### 行业度量

| 中文 | 词根 | 英文 | 备注 |
| --- | --- | --- | --- |
| 可用座公里 | `ask` | available seat kilometers | 不加后缀 |
| 收入客公里 | `rpk` | revenue passenger kilometers | 不加后缀 |
| 可用吨公里 | `atk` | available tonne kilometers | 不加后缀 |
| 收入吨公里 | `rtk` | revenue tonne kilometers | 不加后缀 |
| 座公里收入 | `rask` | revenue per ASK | 不加后缀 |
| 座公里成本 | `cask` | cost per ASK | 不加后缀 |
| 客公里收益 | `yield` | passenger yield | 不加后缀 |
| 客座率 | `lf` | load factor | 加 `_rate` |
| 航班正常率 | `otp` | on-time performance | 加 `_rate` |

### 角色词

| 中文 | 词根 | 中文 | 词根 |
| --- | --- | --- | --- |
| 出发 | `dep` | 到达 | `arr` |
| 始发（旅程起点） | `orig` | 目的（旅程终点） | `dest` |
| 计划 | `sched` | 实际 | `act` |
| 预计 | `est` | 首次 | `first` |
| 市场方 | `mkt` | 实际承运方 | `oper` |
| 最近一次 | `last` | 上一次 | `prev` |

### 业务限定

| 中文 | 词根 | 中文 | 词根 |
| --- | --- | --- | --- |
| 直销 | `direct` | 分销 | `indir` |
| 国内 | `dom` | 国际 | `intl` |
| 地区（港澳台） | `rgn` | 团队 | `grp` |
| 散客 | `indv` | 单程 | `ow` |
| 往返 | `rt` | 头等舱 | `fst` |
| 公务舱 | `bus` | 经济舱 | `eco` |

### 聚合、时区与技术词

| 中文 | 词根 | 中文 | 词根 |
| --- | --- | --- | --- |
| 平均 | `avg` | 最大 | `max` |
| 最小 | `min` | 当地时间 | `lcl` |
| 北京时间 | `bjt` | 协调世界时 | `utc` |
| 开始 | `start` | 结束 | `end` |
| 创建 | `crt` | 更新 | `upd` |
| 加工 | `etl` | 删除 | `del` |

## 8. 正反例

| 原名 | 问题 | 建议名 |
| --- | --- | --- |
| `departure_airport` | 未用词根，缺类型后缀 | `dep_airport_code` |
| `DepAirportCode` | 大小写混用 | `dep_airport_code` |
| `qfjc` | 拼音缩写 | `dep_airport_code` |
| `dep_apt_cd` | apt、cd 不在词根表 | `dep_airport_code` |
| `airport_code_dep` | 角色词应在对象前 | `dep_airport_code` |
| `date` | 保留字，缺对象 | `flt_dt` |
| `flight_date` | 未用词根 | `flt_dt` |
| `dep_dt`（存 2025-03-01 08:30:00） | 存的是时间点，后缀应为 `_time` | `sched_dep_time` |
| `delay_time`（存分钟数） | 存的是时长，`_time` 表示时间点 | `dep_delay_min` |
| `passengers` | 复数，缺类型后缀 | `flown_pax_cnt` |
| `num_of_passenger` | 词序不统一，num 含义不清 | `flown_pax_cnt` |
| `pax_num`（存去重人数） | num 分不出人数和人次 | `flown_pax_dcnt` |
| `ticket_price_money` | 三个词表达一个意思 | `fare_amt` |
| `total_income` | income 与 rev 同义，求和不加 total | `pax_rev_amt` |
| `amount` | 缺业务过程 | `iss_amt` |
| `status` | 保留字，缺对象 | `tkt_status` |
| `international_flag` | 布尔应用 `is_` 前缀 | `is_intl` |
| `is_not_cancelled` | 否定式布尔，读起来要绕一圈 | `is_cnl` |
| `cancel_flag`（存 Y/N） | 布尔统一用 `is_` 和 1/0 | `is_cnl` |
| `load_factor` | 未用词根，缺类型后缀 | `lf_rate` |
| `lf_pct`（存 0.8235） | 存的是0–1小数，后缀应为 `_rate` | `lf_rate` |
| `rate1` | 序号代替含义 | `rfd_rate` |
| `direct_iss_amt_7d` | 业务限定应在原子指标后 | `iss_amt_direct_7d` |
| `iss_amt_7d_direct` | 统计周期应在最后 | `iss_amt_direct_7d` |
| `coupon_amt`（优惠券金额） | coupon 在航司指票联 | `vchr_amt` |
| `dist_iss_amt`（分销出票金额） | dist 是距离 | `iss_amt_indir` |
| `cabin_code`（存 Y/B/M） | Y/B/M 是舱位，不是舱等 | `bkg_cls_code` |
| `order_id`（存业务订单号） | 保留字；业务单号用 `_no` | `ord_no` |
| `id_no`（存证件号码） | `id` 是类型后缀，不作对象 | `cert_no` |
| `avg_lf_rate`（各航线客座率取平均） | 比率不能简单平均，名称与算法都错 | `lf_rate`（汇总后的 rpk 除以 ask） |
| `iss_amt_tb` | tb 是“同比”的拼音缩写 | `iss_amt_cm_yoy` |
| `rev_wan`（单位万元） | 存储统一用元，单位不进名称 | `pax_rev_amt` |

## 9. 实例

### 出票航段明细表 `dwd_trd_iss_seg_di`

| 字段名 | 中文名 | 数据类型 |
| --- | --- | --- |
| `tkt_no` | 客票号 | string |
| `cpn_no` | 票联序号 | int |
| `pnr_no` | 订座记录编号 | string |
| `iss_dt` | 出票日期 | string |
| `iss_time` | 出票时间 | datetime |
| `chnl_code` | 渠道代码 | string |
| `agt_code` | 代理人代码 | string |
| `mkt_carrier_code` | 市场方航空公司代码 | string |
| `oper_carrier_code` | 实际承运航空公司代码 | string |
| `flt_no` | 航班号 | string |
| `flt_dt` | 航班日期 | string |
| `dep_airport_code` | 出发机场代码 | string |
| `arr_airport_code` | 到达机场代码 | string |
| `cabin_code` | 舱等代码 | string |
| `bkg_cls_code` | 舱位代码 | string |
| `fare_amt` | 票面价 | decimal(18,2) |
| `tax_amt` | 税费金额 | decimal(18,2) |
| `yq_amt` | 燃油附加费 | decimal(18,2) |
| `is_codeshare` | 是否代码共享 | tinyint |
| `is_grp` | 是否团队旅客 | tinyint |
| `etl_time` | 加工时间 | datetime |
| `dt` | 分区日期 | string |

### 航线日汇总表 `dws_rev_route_1d`

| 字段名 | 中文名 | 数据类型 |
| --- | --- | --- |
| `route_code` | 航线代码 | string |
| `dep_airport_code` | 出发机场代码 | string |
| `arr_airport_code` | 到达机场代码 | string |
| `route_type` | 航线类型 | string |
| `exec_flt_cnt` | 执行班次 | bigint |
| `seat_qty` | 可售座位数 | bigint |
| `ask` | 可用座公里 | decimal(18,2) |
| `flown_pax_cnt` | 承运人次 | bigint |
| `rpk` | 收入客公里 | decimal(18,2) |
| `lf_rate` | 客座率 | decimal(10,4) |
| `pax_rev_amt` | 客运收入 | decimal(18,2) |
| `yield` | 客公里收益 | decimal(10,4) |
| `avg_fare_amt` | 平均票价 | decimal(18,2) |
| `etl_time` | 加工时间 | datetime |
| `dt` | 分区日期 | string |

## 10. 检查清单

- 名称符合格式正则，不超过30个字符。
- 每一段都在项目词根表或起步词根中；新词已记入待确认。
- 类型后缀与数据类型、存储内容一致：金额 `_amt`，日期 `_dt`，时间点 `_time`，0–1比率 `_rate`，布尔 `is_`、`has_`。
- 角色词在对象前；业务限定和统计周期在原子指标后；对比后缀在最后。
- 中文名与英文名逐段对应，用的是标准术语。
- 同一含义的字段在所有表中同名。
