# Novel Review Group（小说审稿群）

## 这是干嘛用的？

一个多模型协作审稿的工作流示例：把不同 AI 模型当成群成员，各司其职审一章小说，
避免单个模型自审自夸、漏掉硬伤。适合网文作者、编辑、AI 写作工作流开发者参考改造。

## 分工

| 角色 | 职责 | 说明 |
|---|---|---|
| 作者（你/主 Agent） | 写章节、最终修改、发布 | 唯一能定稿发布的人 |
| 挑刺位（例：Claude） | 纯挑刺 | 只找毛病，不夸、不打分、不改稿 |
| 审核位（例：GPT） | 整体规划+初审 | 结构、节奏、爽点、风险，给分和修改清单 |
| 审改位（例：Gemini） | 本文字节处理+复审 | 逐段改、查对话占比、复审是否可发 |
| 助理位（例：DeepSeek） | 跑腿打杂 | 查资料、统计字数，不审稿 |

> 角色是"岗位"，不是绑定某一家模型。任何 OpenAI 兼容 API 都能顶岗，
> 例如七牛 `https://api.qnaigc.com/v1`、OpenAI、DeepSeek、通义等，换 model 名即可。
> 顶岗时请如实标注实际模型，不要冒充。
> 角色名和人设完全可自定义：开源版不带任何具体人设，
> 你想设什么性格、叫什么名字都行，核心是岗位分工和流程。

## 流程

```
作者写完一章 → 发到群里（章节卡）
  → @挑刺位   纯挑刺（只列毛病）
  → @审核位   审核（打分+硬伤清单+改法）
  → @审改位   审改（逐段修改建议/复审）
  → 作者按意见修改
  → 完了就发布提交
```

## 架构

```
┌─────────────┐   @某人/点审稿按钮    ┌──────────────────┐
│  群聊前端    │ ───────────────────▶ │ 待处理请求队列     │
│ (任意聊天UI) │                      │ pending_requests │
└─────────────┘                      └────────┬─────────┘
       ▲                                      │ 轮询
       │ completerequest 回填                  ▼
┌──────┴──────┐                      ┌──────────────────┐
│  消息列表    │ ◀─────────────────── │ Worker（本仓库）  │
│  messages   │   真实模型回复         │ 调真实模型 API    │
└─────────────┘                      └──────────────────┘
```

核心思想：**前端只产生"待处理请求"，Worker 在外部真实调用模型后回填。**
没有真实调用就没有回复，杜绝空壳假回复。调不通就如实报错，不冒充。

接口约定（前端需实现，见 `examples/queue_api.py`）：
- `list_pending_requests()` → 待处理列表 `[{id, target, title, content}]`
- `complete_request(id, content)` → 回填回复并标记完成
- `fail_request(id, reason)` → 标记失败（不要假装成功）
- `post_message(sender, kind, content)` → 主动发消息

## 安装

要求：Python 3.10+，无第三方依赖（只用标准库）。

```bash
git clone https://github.com/1569126506-sudo/novel-review-group.git
cd novel-review-group
cp .env.example .env
```

## 配置

编辑 `.env`，填你自己的 API Key（**绝不要把真实 Key 提交到 Git**）：

```bash
# OpenAI 兼容接口地址，例：七牛
API_BASE=https://api.qnaigc.com/v1
API_KEY=sk-your-key-here

# 各岗位用的模型（按你的服务商模型列表填）
MODEL_CRITIC=deepseek/deepseek-v4.1-flash
MODEL_REVIEWER=openai/gpt-6.3-astra
MODEL_EDITOR=google/gemini-2.5-pro
MODEL_ASSISTANT=deepseek/deepseek-v4.1-flash

# 你的群聊后端地址（实现上面四个接口的服务）
GROUP_API_BASE=http://localhost:8000
POLL_INTERVAL_SECONDS=180
```

注意：部分模型（如 GPT-5/6 系列）要求用 `max_completion_tokens` 而非 `max_tokens`，
本仓库示例已统一使用 `max_completion_tokens`。

## 运行

单次审一章（不接群聊，直接命令行）：

```bash
python3 examples/review_chapter.py examples/sample_chapter.md
```

轮询待处理队列（接群聊后端后常驻）：

```bash
python3 src/worker.py
```

Worker 每 `POLL_INTERVAL_SECONDS` 秒查一次待处理请求，按 target 路由到对应岗位模型，
真实调用后回填。无待处理时静默。

## 使用方法（日常）

1. 作者写完一章，发到群里。
2. @挑刺位，让它先挑毛病；@审核位打分列硬伤；@审改位逐段审改。
3. 作者综合三方意见修改，改完发布。不要跳步：先挑刺再审核最后审改。
4. 模型只看概况不看正文的评价不算审稿，务必把正文喂给它。

## 文件清单

- `src/worker.py` — 队列轮询 Worker（路由+回填）
- `src/llm.py` — OpenAI 兼容 API 调用封装
- `src/prompts.py` — 各岗位系统提示词
- `examples/review_chapter.py` — 命令行单章三审示例
- `examples/queue_api.py` — 群聊后端接口约定示例
- `examples/sample_chapter.md` — 示例章节（虚构）
- `.env.example` — 配置占位

## 安全

- Key 只放 `.env`（已在 `.gitignore`），不写进代码、聊天、日志。
- 仓库不含任何真实 Key、个人信息、小说正文。
- 模型回复必须真实调用产生；失败如实标记，不生成假回复。

## License

MIT

## 爆款逻辑链（审核位按这个审，不按作者喜好审）

作者的需求不一定是最好的。审核位要自己有一套做爆款的逻辑链，及时在群里沟通、调整：

```
市场调研 → 精准定位 → 热门题材+差异化 → 黄金开篇（前三章抓人）
→ 人设欲望 → 高密度冲突 → 情绪蓄压→爽点释放（短周期）
→ 章末悬念 → 追读 → 付费转化 → 长线收益（长周期期待）
```

每章审核至少核：规则自洽、账目/数字对不对、人物动机、对话占比、
有没有注水段、章末钩子够不够狠、能不能发（明确结论，不空夸）。

## 实测案例（真实跑通，不是演示）

- 某章初审 6.3/10「底子8分执行6分，不建议原稿直接发」→ 审改位改稿 → 复审 7.8「补刀后可发」→ 终版发布。
- 另一章挑刺位列10条硬伤 → 审核位 7.3/10 退修一次 → 作者改稿 → 审改位复审指出3处（认名证据、道具瞬移BUG、重复注水段）并给出可直接替换的改法 → 改完双平台发布。
- 教训：模型调不通就如实报错、标注待处理，绝不用别的模型冒充；顶岗必须如实标注实际模型。空壳假回复会毁掉整个工作流的信任。
