![uppercrusteve — 定时流水线 · 数据抓取与清洗](./assets/hero.svg)

> ### ChataiPro API · Qwen4 免费体验 · 付费主推 Uncensored 取向的 DeepSeek V4 Flash
>
> 想找一个回答边界更宽的模型？先[注册账号](https://api.chataipro.ccwu.cc/register) **免费体验 Qwen4 引流入口**；需要更少设限的对话风格，可了解付费主打的 **Uncensored 取向 DeepSeek V4 Flash**。
>
> **注意：不是全站免费。** Qwen4 免费范围以站内说明及邮件确认为准；付费模型当前**没有开通自助充值**，必须通过邮件联系 **uppercrusteve@gmail.com** 充值。[注册入口](https://api.chataipro.ccwu.cc/register) · [邮件咨询充值](mailto:uppercrusteve@gmail.com?subject=ChataiPro%20API%20充值咨询) · [推广详情与 FAQ](https://uppercrusteve.github.io/chataipro-api/)

做信息化：定时采集、数据清洗、流水线门禁。工具是我干活的法子——每道容易出错的工序先手工做一遍，再固化成能复算、能测、断在哪能续跑的代码。夜里机器空着就跑采集和校验，白天只处理需要人判断的那一小截。

手上三块：夜间空窗里跑的采集—筛选—校验—发布流水线；多源抓取、编码清洗与快照留档，源挂了标记不停机；单位侧的网络与模型网关接入、环境核验、账号和元数据整理。

工具全部 MIT、带测试、写明边界。哪个不好用或者数字不对，直接开 issue。

## 先看常用的

如果第一次来，不必从头翻夜班清单。这几个是有人真实使用、或上手成本最低的入口：

- **[jd-qiandao-skill](https://github.com/uppercrusteve/jd-qiandao-skill)** — 给 AI Agent 用的京东签到、免费浏览任务与免费抽奖 skill；只认接口、余额和明细，把风控遮罩、假阳性与失败边界写进仓库。已有外部用户 star 与 fork。
- **[zh-punct](https://github.com/uppercrusteve/zh-punct)** — 中文排版体检 CLI：只报机器判得准的标点形态问题，低误报，可接 pre-commit 与 GitHub Actions；`--fix` 只改无歧义项。
- **[thesis-forge](https://github.com/uppercrusteve/thesis-forge)** — 把 Markdown 学位论文构建成通用中文高校格式的 A4 `.docx`，并顺手做标题、题注、引用与标点体检；有真实生成的合成样例 DOCX/PDF 可先看效果。
- **[colorproof](https://github.com/uppercrusteve/colorproof)** — 论文、海报和汇报图表出图前的配色体检：模拟三种色觉缺陷与灰度打印，检查对比度；零依赖、离线、可进 CI。
- **[lottery-log 在线版](https://uppercrusteve.github.io/lottery-log/)** — 记录双色球、大乐透与竞彩，开奖自动判奖；数据只存在你自己的私有仓，支持 Web 与 Android。打开即用，也可[看源码](https://github.com/uppercrusteve/lottery-log)。
- **[高原徒步助手](https://uppercrusteve.github.io/ams-check/)** — 上高原前算净上升并走一遍 Lake Louise 自评，离线可用，数据只留本机。
- **[agentrun](https://github.com/uppercrusteve/agentrun)** — 给 Agent 调外部命令的统一 JSON 信封：超时、截断、退出码与编码都有固定字段。
- **给开发者的自动化**：[repo-steward](https://github.com/uppercrusteve/repo-steward) 每日仓库体检、固定版本格式化、护栏验证与可回滚账本；[github-growth](https://github.com/uppercrusteve/github-growth) Stars / Forks / 流量增长账本与每日简报；[hotradar](https://github.com/uppercrusteve/hotradar) 可定时、可交付的全网热榜指数。

想找特定场景的工具，可以按下面的「写作与文档 / 日常小工具 / 夜班流水线」浏览；也欢迎直接开 issue 说你卡在哪。

[液态玻璃站](https://uppercrusteve.github.io/liquid-glass-profile/) · [夜班流水线](#夜班流水线) · [抓取与清洗](#抓取与清洗) · [写作与文档](#写作与文档) · [日常小工具](#日常小工具) · [开 issue](https://github.com/uppercrusteve/ams-check/issues)

## 夜班流水线

深夜机器空着的那几个小时，自动跑一遍：扫 GitHub 上的东西 → 打分筛 → 转化成一个可开源的小工具 → 校验 → 推仓库并挂到这页。只在北京时间 01:00–06:00 且机器空闲时动，白天手动跑要显式放行。

硬门禁在前：三关不过就整晚跳过，不硬跑。判定只认硬信号——测试全绿、有来源说明、slug 合法、没发过、同名仓库不存在，五条同时满足才发，一晚最多两条。任何一步失败记断点和错误，仓库建成而主页没挂上，下次只补主页不重建。打分侧另有去重指纹：同一个仓下轮 star 没涨两成就扣分，旧闻自然沉底。

下面是它 2026-11-25 夜里自己发出来的三件东西。

<!-- autopub:begin 下面到 autopub:end 之间的条目由 nightshift 流水线夜里自动追加；只插新的，不改已有条目，手改也安全 -->

### [forge-lint](https://github.com/uppercrusteve/forge-lint)

给「一夜之间攒出来的 skill / 工具目录」做体检。规则来自真实出事点，不来自想象。夜班流水线 2026-11-25 自动产出，未过人工过目。

```bash
python lint.py ../some-skill-dir            # 人读清单
```


### [stage-ckpt](https://github.com/uppercrusteve/stage-ckpt)

给夜间流水线的阶段加「步级断点」：断在哪步，下个窗口从哪步续。夜班流水线 2026-11-25 自动产出，未过人工过目。

```bash
bash example/run-digest.sh
```


### [score-bench](https://github.com/uppercrusteve/score-bench)

一个打分器的排序回归台。给人已经挑过的正例和已经扔掉的负例，量出「谁压着谁」。夜班流水线 2026-11-25 自动产出，未过人工过目。

```bash
python bench.py                    # 默认跑 scorer/score.py，过闸返回 0
```


### [geom-lint](https://github.com/uppercrusteve/geom-lint)

把「版面歪了」变成一组能进 CI 的几何谓词。给一张带显式坐标的 HTML/SVG，它按事先固定的参考线逐条判：边缘有没有落在列上、文字有没有离基线、间距是不是节奏的整数倍、块有没有压进 gutter、有没有不明重叠、有没有出画布。每条都指到元素、报出像素差，最后给分和退出码。夜班流水线 2026-11-26 自动产出，未过人工过目。

```bash
python -m geomlint --print-guides --width 1280 --height 800 --cols 12 --margin 40 --gutter 24 > guides.json
```


### [skillcc](https://github.com/uppercrusteve/skillcc)

一份 skill 源码，编译出多个 harness 的副本，并用内容哈希确认副本没被手改过。夜班流水线 2026-11-26 自动产出，未过人工过目。

```bash
python -m skillcc build                       # 校验 + 写 dist/
```


### [upstream-gate](https://github.com/uppercrusteve/upstream-gate)

把一个候选目录的 `upstream.md` 当合同来审：借鉴了谁、什么许可、能不能搬代码、我们到底改了什么。夜班流水线 2026-11-26 自动产出，未过人工过目。

```bash
python -m upstream_gate path/to/candidate          # 判定
```


### [entry-lint](https://github.com/uppercrusteve/entry-lint)

审 skill 包的**入口面**：slash 入口是不是只收窄参数，检查项有没有真的落到 skill 文件里。夜班流水线 2026-11-27 自动产出，未过人工过目。

```bash
python -m entrylint path/to/pkg                 # 人看的判定
```


### [manifest-lint](https://github.com/uppercrusteve/manifest-lint)

装之前先问一句：这个 skill 背着你联网了吗、读凭据了吗、调了你机器上没有的命令？夜班流水线 2026-11-27 自动产出，未过人工过目。

```bash
python -m manifest path/to/pkg                     # 判定
```


### [agentrun](https://github.com/uppercrusteve/agentrun)

agent 调外部命令，最烦的不是命令本身，是每家输出格式都不一样：有的往 stdout 打进度，有的把错误混进 stdout，有的挂住不动，有的一次吐 40 万字符。这个装一层信封，把「跑没跑成、为什么没跑成、输出了多少」变成固定字段，让调用方只管读 JSON。夜班流水线 2026-11-28 自动产出，未过人工过目。

```bash
python agentrun.py --json -- python -c "print('hi')"
```


### [counter-cover](https://github.com/uppercrusteve/counter-cover)

「反例要占三成」这句话谁都会说，没人量过。这个工具把它变成两个能跑的数：反例区占正文多少字、已知的十二类图表缺陷被当成几条反例写下来。只认反例区里的提法——正文里顺口说一句「注意标签重叠」不算，因为那正是出事的写法。夜班流水线 2026-11-28 自动产出，未过人工过目。

```bash
python cover.py score --doc fixtures/good.md          # PASS, 退出 0
```


### [digest-provenance](https://github.com/uppercrusteve/digest-provenance)

给 markdown 摘要做出处体检：每条判断必须带 `owner/repo` 和抓取日期，且引用要能在当天的采集记录里查到。夜班流水线 2026-11-29 自动产出，未过人工过目。

```bash
python provlint.py digest.md --raw raw.json --today 2026-11-29
```


### [skillcast](https://github.com/uppercrusteve/skillcast)

一份 skill 源文，投到多个 agent 工具的目标格式，并且**丢字段这件事必须留痕**。夜班流水线 2026-11-29 自动产出，未过人工过目。


### [endpoint-contract](https://github.com/uppercrusteve/endpoint-contract)

skill 只要联网，就得先交契约：端点、鉴权、限流、验证日期。没验过的标 `untested`，自己写 `validated` 不算。夜班流水线 2026-12-01 自动产出，未过人工过目。

```bash
python contract.py check fixtures/good.json --today 2026-11-25
```


### [nocover-diff](https://github.com/uppercrusteve/nocover-diff)

重写上游 skill 之前先算一遍：本地到底比上游多了什么，还缺什么。同名不等于可以覆盖。夜班流水线 2026-12-01 自动产出，未过人工过目。

```bash
python nocover.py plan --local fixtures/local.json --upstream fixtures/upstream.json --today 2026-11-25
```


### [citecheck](https://github.com/uppercrusteve/citecheck)

`upstream.md` 最容易写成一段漂亮的自我说明：借了谁、什么许可、我们改了哪儿，全是形容词。 真正能核的只有一样——**指到上游的那个文件，点得开**。这个工具只查这件事。夜班流水线 2026-12-02 自动产出，未过人工过目。

```bash
python -m citecheck check upstream.md          # 查一个文件，目录里自带一份可直接跑
```


### [cutbench](https://github.com/uppercrusteve/cutbench)

砍东西最省事的办法是拍脑袋，最贵的办法是砍错。这个工具要求每一次「砍」都带对照 eval： 每条规则要能在保留样本上证明自己没误杀，还要能独立砍掉至少一条本该砍的条目。撑不住就降级、就删。夜班流水线 2026-12-02 自动产出，未过人工过目。

```bash
python -m cutbench run packs/good.json          # 账本，通过退出 0
```


### [offline-lint](https://github.com/uppercrusteve/offline-lint)

「自包含」在 README 里是形容词，在别人机器上是运气。 Mermaid 块要靠 mermaid.ink 才出图、脚本里 curl 内网地址、路径写死成 `D:/…`—— 作者本机一切正常，换台机器就只剩一屏灰字。这工具把这些查成退出码。夜班流水线 2026-12-09 自动产出，未过人工过目。

```bash
python -m offlinelint .                      # 扫当前目录
```


### [verbatim](https://github.com/uppercrusteve/verbatim)

摘要通病是形容词当证据：「显著提升」「高度一致」「相当扎实」。读完你不知道它究竟看到了什么， 也没法回去核对——因为根本没留下可回查的原文。 verbatim 把规矩压成一条：**每段结论至少挂一条逐字引用，引用的出处必须解析得开、原文必须真含这段话。**夜班流水线 2026-12-09 自动产出，未过人工过目。

```bash
python -m verbatim fixtures/good.md                    # 0
```


### [doneproof](https://github.com/uppercrusteve/doneproof)

「做完了」是这套东西里最便宜的一句话：一行 `grep`、一句自评、一个勾选框，都能让它成立。 但日志里写 `done` 的那一刻，产物长什么样、后来有没有被改过，没有任何凭据。 doneproof 把 done 变成**印章**：先过断言，再给产物算哈希，事后随时复查。夜班流水线 2026-12-09 自动产出，未过人工过目。

```bash
python -m doneproof check examples/digest.spec.json         # 只判定，不盖章
```


### [diagram-type-triage](https://github.com/uppercrusteve/diagram-type-triage)

「画个图」这句话里缺的那一步：先定画哪种，再动手。判不出来就只问一个问题。夜班流水线 2026-12-10 自动产出，未过人工过目。

```bash
python triage.py "机房网络拓扑和跨区链路"
```


### [skill-validated-gate](https://github.com/uppercrusteve/skill-validated-gate)

给 skill 目录里的 `validated` 位装一条证据链。位子谁都能自己盖，盖了要能拿出东西。夜班流水线 2026-12-10 自动产出，未过人工过目。

```bash
python validated_gate.py scan examples
```


### [license-tier-harness](https://github.com/uppercrusteve/license-tier-harness)

一个许可是能直接搬代码、只能隔离着搬、还是只能重写——分三档，配一套能回归的夹具。夜班流水线 2026-12-10 自动产出，未过人工过目。

```bash
python tier.py "Apache-2.0"
```


### [single-source-forge](https://github.com/uppercrusteve/single-source-forge)

一份 skill 单源，校验过了才分发成多个工具的变体。任何一处不合规，`dist/` 一个字节都不动。夜班流水线 2026-12-11 自动产出，未过人工过目。

```bash
python forge.py --source fixtures/source-full --check
```


### [trigger-collision-lint](https://github.com/uppercrusteve/trigger-collision-lint)

skill 越装越多之后，先坏的不是能力，是装载：三个 skill 的 description 都在喊「pdf 表格」，模型每次只能挑一个。这个检查器把触发词重叠算成分数，并列出被强势 skill 盖住的弱 skill。夜班流水线 2026-12-11 自动产出，未过人工过目。

```bash
python collision.py --root path/to/skills
```


### [claim-replay](https://github.com/uppercrusteve/claim-replay)

「审完了」最省的写法是交一篇报告。报告里全是加粗结论，一条命令都没有，读者想验就得自己重敲一遍 —— 多数时候没人敲，于是结论靠信任流通。夜班流水线 2026-12-12 自动产出，未过人工过目。

```bash
python claim_replay.py audit fixtures/good.md          # pass，退出码 0
```


### [iconstyle-drift](https://github.com/uppercrusteve/iconstyle-drift)

图标集最怕的不是画得丑，是第二版就不是一套了。线宽悄悄从 1.5 变 3，调色板里混进一个正红， 圆角从 2 跳到 6 —— 单张都说得过去，放一起就露馅。夜班流水线 2026-12-12 自动产出，未过人工过目。

```bash
python iconstyle.py sample fixtures/corpus -o /tmp/style.json
```


### [oncecycle](https://github.com/uppercrusteve/oncecycle)

周期任务最贵的 bug 不是跑错，是**重跑**：发过的文章再发一遍、处理过的词再起草一遍、确认过的记录再覆盖一遍。 第二个来回之后，你分不清哪些是真做过、哪些是又做了一次。夜班流水线 2026-12-12 自动产出，未过人工过目。

```bash
python -m oncecycle run --state /tmp/s.json --feed /tmp/units.txt --sink /tmp/out.log
```


### [colorproof](https://github.com/uppercrusteve/colorproof)

给论文、海报和汇报图表做投稿前的配色体检：模拟三种色觉缺陷与灰度打印，并检查每个颜色在指定背景上的对比度；零依赖、离线、可进 CI。夜班流水线 2026-12-22 自动产出，未过人工过目。

```bash
python colorproof.py "#d62728,#2ca02c"          # 红绿两色：绿色盲模拟下会报 FAIL
```


### [har2client](https://github.com/uppercrusteve/har2client)

把浏览器 DevTools 导出的 HAR 里的 JSON API 调用转成可运行的单文件类型化 Python 客户端：离线、零第三方依赖、不调用 LLM。夜班流水线 2026-12-23 自动产出，未过人工过目。

```bash
python har2client.py capture.har -o client.py
```


### [jumpfit](https://github.com/uppercrusteve/jumpfit)

[![CI](https://github.com/uppercrusteve/jumpfit/actions/workflows/ci.yml/badge.svg)](https://github.com/uppercrusteve/jumpfit/actions/workflows/ci.yml) [![Python](https://img.shields.io/badge/python-3.10%20%7C%203.12%20%7C%203.13-blue.svg)](#测试与-ci) [![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](。夜班流水线 2026-12-23 自动产出，未过人工过目。

```bash
python -m jumpfit --config examples/forgiving_gap.json
```


### [skilldisclose](https://github.com/uppercrusteve/skilldisclose)

[![CI](https://github.com/uppercrusteve/skilldisclose/actions/workflows/ci.yml/badge.svg)](https://github.com/uppercrusteve/skilldisclose/actions/workflows/ci.yml)。夜班流水线 2026-12-23 自动产出，未过人工过目。

```bash
python -m skilldisclose README.md
```


### [agentready](https://github.com/uppercrusteve/agentready)

离线、确定性、只读的站点审计器：检查一个静态网站对 AI Agent 是否**可读、可解析、可操作**，给出带 `文件:行:列` 证据的具体缺口——不是泛泛 SEO lint，也不执行 JavaScript。夜班流水线 2026-12-24 自动产出，未过人工过目。

```bash
python agentready.py path/to/site_dist              # 审计目录（最多 30 个 HTML 页，index 优先）
```


### [answerfirst](https://github.com/uppercrusteve/answerfirst)

结论前置的 Agent 回复结构体检：离线、零依赖、确定性的 Python 3.10+ CLI/库。输入一段 Agent 回复（Markdown 或纯文本），输出可解释的结构指标、分数/等级与带行号/字符位置的告警。夜班流水线 2026-12-24 自动产出，未过人工过目。

```bash
python answerfirst.py reply.md                 # 中文报告
```


### [coldcheck](https://github.com/uppercrusteve/coldcheck)

[![CI](https://github.com/uppercrusteve/coldcheck/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/uppercrusteve/coldcheck/actions/workflows/ci.yml)。夜班流水线 2026-12-24 自动产出，未过人工过目。

```bash
python -m coldcheck examples/draft.json
```


### [captionfit](https://github.com/uppercrusteve/captionfit)

给短视频创作者的 **SRT 字幕可读性体检**：零依赖、离线、确定性的 Python 3.10+ 命令行工具 / 库。它不替你“优化上热门”，只回答一个可验证的问题——**观众来得及读完你的字幕吗？** 逐条给出时长、加权字数、CPS 阅读速度、行宽、与下一条的间隙/重叠，并用中文报告列出** cue 编号、时间段、证据、修改建议**。夜班流水线 2026-12-25 自动产出，未过人工过目。

```bash
python captionfit.py demo.srt                              # 中文文本报告
```


### [jobgap](https://github.com/uppercrusteve/jobgap)

把简历/经历文本和岗位描述放在一起，给出一份**可解释的字面匹配差距报告**：哪些要求被哪些词、哪一行简历命中，哪些要求没有找到字面证据，以及一个透明的覆盖率。离线、确定性、零依赖、Python 3.10+。夜班流水线 2026-12-25 自动产出，未过人工过目。

```bash
python -m jobgap --resume resume.txt --jd jd.txt
```


### [pricelift](https://github.com/uppercrusteve/pricelift)

把订阅付费墙 A/B 实验、涨价保本线和样本量规划算清楚的确定性离线 CLI：以**净收入/用户（NRPU）**为主指标给出 SHIP / HOLD / ROLLBACK，不靠模型心算。夜班流水线 2026-12-25 自动产出，未过人工过目。

```bash
python pricelift.py breakeven --old-price 6.99 --new-price 8.99 --old-conv 0.08 --fee 0.15
```


### [bvhcheck](https://github.com/uppercrusteve/bvhcheck)

[![CI](https://github.com/uppercrusteve/bvhcheck/actions/workflows/ci.yml/badge.svg)](https://github.com/uppercrusteve/bvhcheck/actions/workflows/ci.yml)。夜班流水线 2026-12-26 自动产出，未过人工过目。

```bash
python -m bvhcheck examples/synthetic_reach.bvh
```


### [diffscope](https://github.com/uppercrusteve/diffscope)

[![CI](https://github.com/uppercrusteve/diffscope/actions/workflows/ci.yml/badge.svg)](https://github.com/uppercrusteve/diffscope/actions/workflows/ci.yml)。夜班流水线 2026-12-26 自动产出，未过人工过目。

```bash
python -m diffscope --version
```


### [slocredit](https://github.com/uppercrusteve/slocredit)

离线、确定性的 SRE 可靠性算术 CLI：算清 SLO 还剩多少错误预算、当前 burn rate、多久会烧完，并给出多窗口多燃烧率告警的阈值规划——纯标准库、不联网、不调用模型。夜班流水线 2026-12-26 自动产出，未过人工过目。

```bash
python slocredit.py budget --target 99.9 --window 30 --good 43200 --total 43210
```


### [logscrub](https://github.com/uppercrusteve/logscrub)

[![CI](https://github.com/uppercrusteve/logscrub/actions/workflows/ci.yml/badge.svg)](https://github.com/uppercrusteve/logscrub/actions/workflows/ci.yml) [![Python](https://img.shields.io/badge/python-3.10%20%7C%203.12%20%7C%203.13-blue.svg)](#怎么跑) [![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](L。夜班流水线 2026-12-26 自动产出，未过人工过目。

```bash
python -m logscrub app.log > app.clean.log
```


### [schemadiff](https://github.com/uppercrusteve/schemadiff)

[![CI](https://github.com/uppercrusteve/schemadiff/actions/workflows/ci.yml/badge.svg)](https://github.com/uppercrusteve/schemadiff/actions/workflows/ci.yml) ![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![License: MIT](https://img.shields.io/badge/license-MIT-green)。夜班流水线 2026-12-26 自动产出，未过人工过目。

```bash
python -m schemadiff examples/user-v1.json examples/user-v2.json
```


### [canvascheck](https://github.com/uppercrusteve/canvascheck)

[![CI](https://github.com/uppercrusteve/canvascheck/actions/workflows/ci.yml/badge.svg)](https://github.com/uppercrusteve/canvascheck/actions/workflows/ci.yml)。夜班流水线 2026-12-26 自动产出，未过人工过目。

```bash
python -m canvascheck --version
```


### [cmdguard](https://github.com/uppercrusteve/cmdguard)

[![CI](https://github.com/uppercrusteve/cmdguard/actions/workflows/ci.yml/badge.svg)](https://github.com/uppercrusteve/cmdguard/actions/workflows/ci.yml) ![Python](https://img.shields.io/badge/python-3.10%20%7C%203.12%20%7C%203.13-3776AB) ![dependencies](https://img.shields.io/badge/runtime%20deps-0-brightgreen) ![lice。夜班流水线 2026-12-27 自动产出，未过人工过目。

```bash
python cmdguard.py "rm -rf /"
```


### [gedcomcheck](https://github.com/uppercrusteve/gedcomcheck)

[![CI](https://github.com/uppercrusteve/gedcomcheck/actions/workflows/ci.yml/badge.svg)](https://github.com/uppercrusteve/gedcomcheck/actions/workflows/ci.yml)。夜班流水线 2026-12-27 自动产出，未过人工过目。

```bash
python -m gedcomcheck examples/example.ged
```


### [runwaycalc](https://github.com/uppercrusteve/runwaycalc)

离线、确定性的创业公司现金跑道计算器：给定现金、月收入、月增长率、月支出与可选融资，算可用跑道月数、盈亏平衡月份、到盈亏平衡前的资金缺口，以及一组透明的下行情景敏感性——纯标准库、不联网、不调用模型、不是财务建议。夜班流水线 2026-12-27 自动产出，未过人工过目。

```bash
python runwaycalc.py --cash 100000 --revenue 0 --growth-pct 0 --expenses 10000 --months 24
```

<!-- autopub:end -->

## 同类技能雷达

GitHub 每天都有新的中文 agent skill 包冒出来，大多数只活在时间线里。这一段每天 06:17 扫一遍，只留过门的：描述带中文和 skill/技能、近 60 天推过、≥30 星、非 fork/归档，按技能相关度和新鲜度排，一天最多进五条。同一仓 14 天冷却，star 不涨两成不重复上；区块保留最近七天、最多十五条，旧的自然沉底。只抄仓库自己写的简介和 GitHub 字段，判断留给人，**未过人工过目**。

<!-- skillradar:start -->
最近 7 天过门条目，按上榜时间倒序 · 抓取日期 2026-12-31（北京时间）· 规则见 [`.github/workflows/skill-radar.yml`](./.github/workflows/skill-radar.yml) 和 SKILL.md。**未过人工过目**，点开自己判断。

- 🆕 **[Yuan1z0825/nature-skills](https://github.com/Yuan1z0825/nature-skills)** — 符合nature论文学术表达和科研绘图的Skill（★58753 · Apache-2.0 · 最后推送 2026-12-31）
- ↻ 再上榜 **[oil-oil/oil-ui](https://github.com/oil-oil/oil-ui)** — UI design skill for Claude Code, Codex and other AI agents: explore distinct directions, c…（★4983 · MIT · 最后推送 2026-12-30）
- 🆕 **[peiniwan/home-box-ops](https://github.com/peiniwan/home-box-ops)** — 低配小盒子家庭服务器运维手册：相册、密码库、下载机、同步、Tailscale、AI 管家。可照着做，也是一份给 AI Agent 的 Skill。（★30 · MIT · 最后推送 2026-12-02）
- 🆕 **[gyf2026/zhao-yang-mao](https://github.com/gyf2026/zhao-yang-mao)** — 找羊毛 · 通用 Agent 技能（WorkBuddy / Claude Code / 任意支持 skills 的客户端）：帮你把想要的东西买到最佳优惠，全网比价、核对历史低价、算…（★117 · MIT · 最后推送 2026-11-07）
- 🆕 **[oil-oil/oil-video](https://github.com/oil-oil/oil-video)** — AI motion graphics & video skill for Claude Code, Codex & Cursor — Infinite Whiteboard, ma…（★51 · MIT · 最后推送 2026-12-25）
- 🆕 **[cclank/news-aggregator-skill](https://github.com/cclank/news-aggregator-skill)** — 给 AI Agent 用的新闻聚合 Skill，支持多源采集、正文提取、RSS / Atom 与自定义 OPML 订阅。（★1341 · 无许可证 · 最后推送 2026-12-23）
<!-- skillradar:end -->

## 抓取与清洗

抓取一律先落原始快照再解析，解析失败留原文件，不丢证据。控制台编码是 GBK，中文载荷一律走 UTF-8 文件；图片源靠视觉模型读，读错了不会自己报错，所以拿场次号和时刻做二次校验兜底。源分可用、阻塞两档，阻塞的直接标 `source_status=blocked`，报告照出并注明缺几源——不为了齐整把流程挂死。

调度走系统计划任务，每次先判同槽位十分钟内是否跑过、代理通不通，再决定跑还是退。日志按天按槽落 UTF-8 文件，跑完逐项验产物，缺一个就返回非零。

## 写作与文档

- **[thesis-forge](https://github.com/uppercrusteve/thesis-forge)** Markdown 转 A4 学位论文 DOCX：样式、目录域、三线表、题注，外加一次格式体检。
- **[citecheck-zh](https://github.com/uppercrusteve/citecheck-zh)** 中文稿件的引文与文献表对账：悬空引用、孤立文献、编号断档、坏 DOI，定位到行号。

## 日常小工具

不搭边，谁都能用。

### [高原徒步助手](https://uppercrusteve.github.io/ams-check/)

点开就用，装到桌面后没信号也能开。按昨晚睡眠海拔和今天的最高海拔算净上升，再走一遍 Lake Louise 自评；红旗项一勾，直接判下撤。数据只留本机，不登录。线路海拔是参考值、没有实测，页面里写着来源和核实日期。

### [zh-punct](https://github.com/uppercrusteve/zh-punct)

查中文排版里机器判得准的硬伤：全半角混用、成对符号不闭合、标点连写、`...` 当省略号。代码块、URL、文献行先掩掉再判，误报优先压下去；`--fix` 只落无歧义的那几条。

```bash
pipx install git+https://github.com/uppercrusteve/zh-punct
zh-punct draft.md
```

## 最近发布

<!-- releases:start -->
- [runwaycalc v0.1.0](https://github.com/uppercrusteve/runwaycalc/releases/tag/v0.1.0) — 2026-12-26
- [gedcomcheck v0.1.0](https://github.com/uppercrusteve/gedcomcheck/releases/tag/v0.1.0) — 2026-12-26
- [cmdguard v0.1.0](https://github.com/uppercrusteve/cmdguard/releases/tag/v0.1.0) — 2026-12-26
- [slocredit v0.1.0](https://github.com/uppercrusteve/slocredit/releases/tag/v0.1.0) — 2026-12-25
- [schemadiff v0.1.0](https://github.com/uppercrusteve/schemadiff/releases/tag/v0.1.0) — 2026-12-25
<!-- releases:end -->

## 怎么做事

口径冲突就并排放着，不取平均；公开数据带来源和检索日期，直链失效也留标题；合成演示只用来跑通流程，首屏标注；网格值和实测分开写。每个仓库都有方法说明和「它不干什么」一节。

<sub>数据卡与上面的发布列表由 [`.github/workflows/stats.yml`](./.github/workflows/stats.yml) 每天抓 GitHub API 生成；同类技能雷达由 [`.github/workflows/skill-radar.yml`](./.github/workflows/skill-radar.yml) 每天跑一次，只写仓库字段和抓取日期，不调用模型；头图是手写 SVG，其中两个数字同样由该任务改写，玻璃质感与 [液态玻璃站](https://uppercrusteve.github.io/liquid-glass-profile/) 同源。示例除注明出处外均为合成数据，`ams-check` 的线路海拔是参考值。</sub>

![仓库数据：仓库数、测试数、CI 结论与星标，由 Actions 每天生成](./assets/stats.svg)
