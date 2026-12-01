---
name: skill-radar
description: 找 GitHub 上与 muse-skills 同类的中文 Agent Skill 仓库，按硬信号过门、去重、带出处写进主页「同类技能雷达」区块。当用户说「有没有类似 muse-skills 的项目」「看看今天冒出来的中文 skill」「谁的 skill 包值得抄」「同类技能雷达」「主页雷达」「把类似的技能汇总一下」时使用。也用于手工巡检、调门限、解释某条为什么上榜。不要只凭印象列 repo——先跑脚本。
allowed-tools: Read, Write, Edit, Bash, WebFetch
---

# 同类技能雷达

把「GitHub 上又冒出什么中文 skill 包」从刷时间线变成一次可复算的扫描：搜索 → 硬信号过门 → 去重 → 写带出处的条目。脚本不调用模型，所以既能本地跑，也能挂成每日 Action，不需要 API Key。

**它只管找和记，不管夸。** 每条都留 `owner/repo`、抓取日期、许可证、最后推送日期和星数，判断留给人。

## 先看清它不做什么

- 不读正文、不总结 README、不评测质量。`description` 是仓库自己写的，不是本工具的判断。
- 不排「最佳」。分数只是排序用，不对外展示。
- 不碰 fork、归档、60 天没推送、描述里没有中文、描述里没有 skill/技能/提示词、少于 30 星的仓库。
- 仓库树里有 `SKILL.md` 只加分、不是硬门：有的项目把 300 条技能直接写在 README 里（例如锚点 `muse-skills`），硬卡会把它们全漏掉。
- 不重复上榜：同一仓 14 天冷却，star 不涨两成也不再上。

## 跑法

在**主页仓库根目录**执行（区块写在根目录 `README.md`，去重账本在 `_data/skill-radar.json`）：

```bash
# 只看，不落盘
GITHUB_TOKEN=$(gh auth token) python skills/skill-radar/scripts/scan.py --dry-run

# 真写：替换 README 的 skillradar 区块，更新账本
GITHUB_TOKEN=$(gh auth token) python skills/skill-radar/scripts/scan.py

# 用固定样本验证逻辑，不联网
python skills/skill-radar/scripts/scan.py --fixtures skills/skill-radar/fixtures/search.json --today 2026-12-01 --dry-run
python -m unittest discover -s skills/skill-radar/tests
```

参数：

| 参数 | 作用 |
|---|---|
| `--dry-run` | 只打印，不写 README/账本 |
| `--limit N` | 本轮最多写几条，默认 5 |
| `--max-candidates N` | 过静态门后最多查多少个树的 `SKILL.md`，默认 30 |
| `--include-seen` | 忽略冷却与涨幅，用于人工补查 |
| `--today YYYY-MM-DD` | 固定日期，便于复现和测试 |
| `--fixtures PATH` | 用 JSON 样本代替线上搜索 |
| `--no-strict` | 所有查询都失败时仍退出 0 |

退出码：`0` 正常（含今天 0 条），`2` 全部查询失败或找不到 README。

## 硬门（任何一条不过就丢）

在 `gate()` 里，按代价从低到高：

1. slug 是 `owner/repo`，不是本仓
2. 非 fork、非 archived
3. 描述 ≥ 8 字符且含中文
4. ≥ 30 星
5. 60 天内推送过
6. 描述里出现 `skill` / `技能` / `提示词` / `prompt`

另外两条不进硬门，只影响排序：仓库名或 topics 带 skill、树里任意位置有 `SKILL.md`。

没有许可证不淘汰（这类项目常见），但必须把 `无许可证` / `许可证不明` 原样印出来。

## 去重账本

`_data/skill-radar.json` 同时承担去重和渲染数据源，每条记录带 `first_seen`、`last_seen`、`stars`、`desc`、`license`、`pushed`。区块只渲染 `last_seen` 在最近 7 天内的条目，按上榜时间倒序，最多 15 条；更早的留在账本里继续去重，不出现在页面上。

规则：首次见到直接可上榜；之后再上需同时满足「距首见 ≥ 14 天」且「当前 star ≥ 记录值 × 1.2」。星数只升不降。账本随 Action 一起提交，**别手工删条目**，删了等于让它重新上榜。

## 输出约定

只改 `<!-- skillradar:start -->` 与 `<!-- skillradar:end -->` 之间；标记不存在就追加到文末。首行固定写抓取日期和「未过人工过目」。

每条一行：

```
- 🆕 **[owner/repo](https://github.com/owner/repo)** — 清理过的描述（★928 · MIT · 最后推送 2026-10-20）
```

- 星数、许可证、推送日期都来自 GitHub 字段；`🆕` 表示首见，`↻ 再上榜` 表示按规则重新上榜，老条目无标记。
- 只展示最近 7 天、最多 15 条；`--limit` 限制的是**本轮最多新增几条**，不是展示条数。
- 描述去零宽字符、折叠空白、转义 markdown 元字符、截 90 字。
- 窗口内没有条目时，明确写「最近七天没有过门条目」，不留空区块。
- 有查询失败时在末尾用 `<sub>` 注明失败条数，不假装结果完整。

## 失败处理

- 单个查询失败：记一条 note，继续跑其余查询。
- 全部查询失败：`ApiError`，默认退出 2，不覆盖旧区块。
- `SKILL.md` 检查失败：只少 20 分，不丢候选。
- 树太大被 truncated：仍按已返回的路径判断。

## 改门限的时候

改 `MIN_STARS` / `STALE_DAYS` / `COOLOFF_DAYS` / `GROWTH` 要同时改本文件和测试。宁可漏，不要放进来又天天重复。
