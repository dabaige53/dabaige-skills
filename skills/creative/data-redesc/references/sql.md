# 从 SQL 提取口径

从完整 SQL、公式或 DDL 中提取口径。沿结果回查上游的分类、缺失值处理、关联和过滤。业务描述写影响结果或解释的规则，表达式和技术细节留在技术口径和依据中。

## 步骤

1. **粒度**：GROUP BY 和主键决定“每行代表什么”。
2. **范围**：WHERE、JOIN 条件、HAVING 逐条翻译成“仅统计……”“不含……”。
3. **计算**：聚合函数、分子分母、去重键、窗口排序。
4. **日期**：哪个字段决定归属日期，用哪个时区。
5. **核对**：逐条比对实际实现与已确认的业务定义。存在差异时，说明实现的实际行为、现行公共口径及差异。能靠数据区分时，让同一组最小样例从上游分类走到最终结果，覆盖会改变判断的边界值。

完成标准：影响结果的规则可回查，业务读者能从描述理解统计边界，评审者能沿技术依据复算。

## 对照

| SQL 写法 | 业务口径写法 |
| --- | --- |
| `WHERE flt_status = 'EXEC'` | 仅统计已执行航班 |
| `WHERE flt_type NOT IN ('CHTR', 'FERRY')` | 不含包机和调机 |
| `WHERE dt BETWEEN date_sub('${bizdate}', 6) AND '${bizdate}'` | 近7日：统计日及之前6日 |
| `dt = '${bizdate}'` | 统计日当日，按分区日期归属 |
| `GROUP BY route_code, dt` | 统计粒度：航线×日 |
| `SUM(x)` | {x}合计 |
| `COUNT(*)` | 按行计数；写明一行代表什么，如“每个航段计1次” |
| `COUNT(DISTINCT cert_no)` | 按证件号码去重 |
| `SUM(a) / SUM(b)` | 由{a}合计除以{b}合计计算得出 |
| `AVG(a / b)` | 各行比率的简单平均：比率指标通常应为 `SUM(a) / SUM(b)`，记入问题“汇总方式错误” |
| `INNER JOIN dim_route` | 只统计能匹配到航线维表的记录；匹配不上的记录会被丢弃，记入待确认 |
| `LEFT JOIN … COALESCE(x, 0)` | 匹配不上时按0计 |
| `NULLIF(ask, 0)` | 可用座公里为0时结果为空 |
| `CASE WHEN … THEN 1 ELSE 0 END` | 判定规则：满足{条件}计为是 |
| `ROW_NUMBER() OVER (PARTITION BY tkt_no ORDER BY upd_time DESC) = 1` | 同一客票取最近一次更新的记录 |
| `HAVING COUNT(*) >= 20` | 仅保留执行班次不少于20班的航线 |
| `UNION ALL` | 合并{A}与{B}，不去重 |
| `WHERE is_del = 0` | 剔除源系统已删除的记录 |
| `from_utc_timestamp(x, 'Asia/Shanghai')` | 按北京时间 |

## 示例

材料：

```sql
SELECT r.route_code,
       SUM(f.rpk) / NULLIF(SUM(f.ask), 0) AS lf_rate
FROM dwd_flt_leg_di f
JOIN dim_route r ON f.route_code = r.route_code
WHERE f.dt BETWEEN '2025-10-01' AND '2025-10-31'
  AND f.flt_status = 'EXEC'
  AND f.flt_type NOT IN ('CHTR', 'FERRY')
  AND r.route_type = '1'
GROUP BY r.route_code
```

逐条翻译：

| SQL | 业务口径 |
| --- | --- |
| `GROUP BY r.route_code` | 每行对应一条航线 |
| `f.dt BETWEEN '2025-10-01' AND '2025-10-31'` | 2025年10月，按航班日期 |
| `f.flt_status = 'EXEC'` | 仅统计已执行航班 |
| `f.flt_type NOT IN ('CHTR', 'FERRY')` | 不含包机和调机 |
| `r.route_type = '1'` | 仅国内航线 |
| `JOIN dim_route` | 未匹配到航线维表的航节不计入（待确认是否存在这类航节） |
| `SUM(f.rpk) / NULLIF(SUM(f.ask), 0)` | 收入客公里合计除以可用座公里合计；可用座公里为0时为空 |

描述：

> 2025年10月国内航线客座率，指各国内航线10月航班座位被付费旅客占用的程度，按飞行距离加权。由收入客公里合计除以可用座公里合计计算得出，按航班日期统计，仅含已执行航班，不含包机和调机。常用于比较各国内航线的运力利用；同一航线不同月份比较时注意季节因素。

技术口径：`SUM(rpk) / NULLIF(SUM(ask), 0)`，来源 `dwd_flt_leg_di` 关联 `dim_route`，过滤 `flt_status = 'EXEC'`、`flt_type NOT IN ('CHTR','FERRY')`、`route_type = '1'`。

待确认：内连接航线维表会丢弃未匹配的航节，需确认航线维表覆盖全部国内航线。
