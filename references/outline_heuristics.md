# Outline Heuristics

Use these rules to infer a report table of contents from raw teacher requirements.

## Common Mapping

| Requirement phrase | Suggested section |
|---|---|
| 背景、意义、研究内容 | 研究背景与内容 |
| 原始数据、缺失值、异常值、编码、归一化 | 数据与特征工程 |
| 聚类、分类、实验流程、方法选择 | 实验设计 |
| 主控因素、相关性、物理机理 | 实验设计 or 实验结果与分析 |
| 三种方法、模型优化、评价、源代码 | 实验结果与分析 + 附录 |
| 学习曲线、消融、附加实验 | 附加探索或学习曲线 |
| 总结、思考、改进 | 总结、思考与改进 |
| 封面、字体、命名、邮箱、截止日期 | 提交规范 or 附录 |

## Depth Rules

- If the teacher assigns point values, mirror those point values in section emphasis.
- If the user wants high score, add comparison experiments, negative results, limitation analysis, and actionable improvement suggestions.
- If the data task was already completed, make the report quote exact metrics and artifact paths.
- If the report must be concise, move source code lists and long tables to appendices.

## Default Sections

1. 研究背景与内容
2. 数据来源与特征工程
3. 实验设计与方法
4. 实验结果与分析
5. 附加探索
6. 总结与改进
7. 附录
