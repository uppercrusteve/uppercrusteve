# skill-radar

扫 GitHub 上与 [muse-skills](https://github.com/jasonbitsmith/muse-skills) 同类的中文 Agent Skill 仓库，过门、去重，写进主页的「同类技能雷达」区块。

- 脚本不调模型，Action 里无需模型 Key。
- 每条带 `owner/repo`、抓取日期、许可证、最后推送日期。
- 用过即见：fork / 归档 / 60 天没推 / 没中文描述 / 少于 30 星 / 没有 `SKILL.md` 一律不进。
- 同一仓 14 天冷却，star 不涨两成不再上。
- 页面只保留最近 7 天、最多 15 条；账本永久保留用于去重。

## 快速开始

```bash
python -m unittest discover -s tests
python scripts/scan.py --fixtures fixtures/search.json --today 2026-12-01 --dry-run
GITHUB_TOKEN=$(gh auth token) python scripts/scan.py --dry-run
```

在主页仓库根目录运行时才会写 `README.md` 和 `_data/skill-radar.json`。

规则和参数见 [SKILL.md](./SKILL.md)。

## 已知边界

- GitHub 搜索对中文召回差，查询是固定的几条，漏是常态。
- 只看仓库元数据与树里的 `SKILL.md`，不看内容质量。
- 依赖搜索接口限流；`GITHUB_TOKEN` 是 5000 次/小时那一档，匿名只有 60。
