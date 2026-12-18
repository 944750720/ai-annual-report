"""Local rule-based task classification and keyword extraction. No models, no network."""

from __future__ import annotations

import re
from collections import Counter

CATEGORIES: list[tuple[str, str, str]] = [
    ("auto", "自动化任务", r"定时|scheduled|cron|每天|每日|每周|凌晨检查|自动(检查|同步|绑定|发)|\d{1,2}:\d{2}\s*发|检查结果|巡检|heartbeat"),
    ("pm", "项目管理", r"meegle|jira|工单|ticket|okr|kpi|周会|排期|标完成|进展|跟进|里程碑|项目工单|工作项|需求单|待办|todo"),
    ("agent", "调教 Agent", r"prompt|提示词|agent|租户|tenant|a/b|回归|client tool|tool|skill|技能|workflow|工作流|模型|llm|rag|mcp|子代理|卡片"),
    ("bugfix", "修 Bug", r"bug|报错|错误|异常|失败|fail|error|exception|traceback|crash|崩|修复|fix|不工作|不生效|跑不通|挂了|panic|stack ?trace|排查|debug|调试|why (is|does)|为什么.{0,8}(不|没)"),
    ("feature", "写新功能", r"实现|新增|添加|加一个|加个|做一个|写一个|开发|implement|add (a|an|the|support)|create|build|feature|功能|接口|endpoint|页面|组件|脚本|script|生成器"),
    ("refactor", "重构优化", r"重构|refactor|优化|optimi[sz]e|clean ?up|简化|simplif|性能|perf|rename|拆分|抽取|迁移|migrat|升级|upgrade"),
    ("review", "代码审查", r"review|审查|评审|看看这段|code ?review|\bpr\b|pull request|\bmr\b|merge request|diff|检查一下|帮我看"),
    ("test", "写测试", r"测试|test|单测|unit ?test|e2e|覆盖率|coverage|pytest|jest|mock|评测|eval"),
    ("devops", "部署运维", r"oncall|值班|上生产|部署|deploy|docker|k8s|kubernetes|helm|ci/?cd|pipeline|流水线|服务器|server|nginx|日志|log|监控|告警|alert|集群|cluster|发布|release|上线"),
    ("data", "数据分析", r"sql|数据|data|统计|分析|analy|报表|dashboard|excel|csv|表格|查询|query|图表|chart|指标|metric"),
    ("docs", "写文档", r"文档|doc|readme|注释|comment|说明|总结|summar|周报|纪要|方案|设计稿|prd|spec|教程|guide|整理"),
    ("learn", "答疑解惑", r"问答|杂问|^btw|侧边|什么意思|有什么|是不是|能不能|可不可以|吗$|背景|是什么|什么是|怎么|如何|explain|解释|what is|how (do|to|does)|原理|区别|difference|为什么|why|学习|learn|介绍|理解"),
    ("git", "Git 杂务", r"\bgit\b|commit|提交|rebase|merge|分支|branch|cherry-?pick|冲突|conflict|push"),
    ("ui", "设计前端", r"ui|ux|css|样式|布局|layout|前端|frontend|react|vue|html|tailwind|设计|design|配色|动画|animation|figma|好看"),
    ("writing", "写作文案", r"文案|写一篇|文章|润色|改写|rewrite|翻译|translat|邮件|email|slack|消息|回复|copy ?writing|标题|slogan|演讲|ppt|slides"),
    ("research", "调研搜索", r"研究|侦察|猎手|行程|评委|播报|找到|调研|research|搜索|search|查一下|找一下|对比|compare|比较|竞品|benchmark|方案选型|survey|look up"),
    ("config", "配环境", r"配置|config|安装|install|环境|setup|设置|settings|权限|permission|mcp|插件|plugin|hook|alias|zsh|brew|npm i|pip install"),
]

_COMPILED = [(k, label, re.compile(p, re.I)) for k, label, p in CATEGORIES]
LABELS = {k: label for k, label, _ in CATEGORIES} | {"other": "其他", "auto": "自动化任务", "code": "写代码"}

CONTAINER_TITLE = re.compile(r"^(万能问答\w*|侧边对话|杂问\w*|问答|对话|聊天|新会话|新对话|你好|hello|hi|untitled|new chat|办公)$", re.I)
CODE_SUBTYPES = {"bugfix", "feature", "refactor", "test", "review", "ui", "devops", "git"}


_INJECTED = r"(artifact-view-context|system-reminder|ide_selection|ide_opened_file|ide_diagnostics|user-prompt-submit-hook|local-command-[\w-]+|command-[\w-]+|environment_context|user_instructions|turn_aborted|[\w-]*context[\w-]*|[\w-]*reminder[\w-]*|[\w-]*event[\w-]*)"
_INJECTED_BLOCK = re.compile(r"<" + _INJECTED + r"\b[^>]*>.*?(</\1>|$)", re.S | re.I)
_ANY_TAG = re.compile(r"</?[A-Za-z][\w-]{0,40}[^>]{0,200}>")


def clean_prompt(text: str) -> str:
    """Remove app-injected wrapper blocks and leftover markup from a user prompt."""
    t = _INJECTED_BLOCK.sub(" ", text or "")
    t = _ANY_TAG.sub(" ", t)
    return re.sub(r"\s+", " ", t).strip()


def clean_prompts(texts: list[str]) -> list[str]:
    """Clean every prompt and drop the ones that were nothing but injected context."""
    return [c for c in (clean_prompt(t) for t in texts) if c]


def classify_with_tools(title: str, has_user: bool, tools: Counter) -> str:
    """Classify a session from its title plus the kinds of tools the AI ran in it.

    tools counts tool groups (edits, shell, web, plans). Window-style titles such
    as a long-lived catch-all chat carry no task, so only the tools decide them.
    """
    t = re.sub(r"\s*[（(](fork|从 \w+ 导入|导入)[）)]", "", title or "").strip()
    t = re.sub(r"^\s*(btw|fyi)\s*[:：]\s*", "", t, flags=re.I)
    container = bool(CONTAINER_TITLE.match(t))
    cat = classify_session([t]) if t and not container else ("other" if has_user else "auto")
    edits, shell, web = tools.get("edit", 0), tools.get("shell", 0), tools.get("web", 0)
    total = sum(tools.values())
    if edits >= 3 and cat not in CODE_SUBTYPES:
        return "code"
    if cat in ("other", "learn") and total >= 8:
        if web >= max(edits, shell) and web >= 3:
            return "research"
        if shell >= 5:
            return "code" if edits else "devops"
    if not has_user and cat in ("other", "learn"):
        return "auto"
    return cat


def classify_session(texts: list[str]) -> str:
    """Return the dominant task category key for a session from its first user prompts."""
    if not texts:
        return "auto"
    texts = [re.sub(r"\s*\(fork\)", "", t) for t in texts]
    score: Counter[str] = Counter()
    for i, t in enumerate(texts[:6]):
        weight = 3 if i == 0 else 1
        for key, _, rx in _COMPILED:
            hits = len(rx.findall(t))
            if hits:
                score[key] += weight * min(hits, 3)
    if not score:
        return "other"
    return score.most_common(1)[0][0]


GENERIC_TERMS = {
    t.lower()
    for t in """
python java javascript typescript golang rust swift kotlin ruby php sql bash shell zsh html css json yaml toml markdown
react vue svelte nextjs node nodejs deno bun vite webpack tailwind docker kubernetes k8s helm terraform nginx redis mysql postgres postgresql sqlite mongodb kafka
git github gitlab api rest grpc graphql http https websocket oauth jwt sdk cli mcp llm prompt agent agents subagent skill skills hook hooks plugin
claude codex cursor gemini copilot grok antigravity windsurf openai anthropic gpt opus sonnet haiku chatgpt deepseek qwen kimi
test tests pytest jest unittest eval evals benchmark lint eslint prettier ruff mypy ci cd pipeline deploy release build debug bug fix refactor review
pr mr commit branch merge rebase diff patch issue ticket readme docs doc slides ppt excel csv pdf png svg canvas chart dashboard
frontend backend server client database cache queue cron schedule log logs metric metrics alert trace tracing monitor
ios android mobile web app ui ux design figma animation layout ai slack lark feishu notion jira confluence gmail calendar chrome safari vscode xcode
token tokens model models cache browser terminal artifact workflow schema config yaml env
""".split()
}

CN_TERMS = """
重构 测试 部署 报错 优化 性能 接口 文档 需求 方案 架构 数据库 前端 后端 页面 组件 脚本 日志 告警 监控 权限 配置 安装 环境 服务器
提交 分支 合并 冲突 评审 审查 发布 上线 回滚 迁移 升级 缓存 并发 异步 线程 内存 超时 重试 限流 鉴权 登录 注册 支付 订单
模型 提示词 评测 数据集 代理 子代理 工作流 流水线 自动化 爬虫 抓取 解析 统计 分析 报表 图表 可视化 表格 周报 总结 纪要 翻译 润色 文案
设计 交互 动画 样式 布局 适配 移动端 小程序 插件 技能 钩子 命令行 终端 定时任务 消息 通知 邮件 截图 图片 视频 音频
单测 覆盖率 类型 注释 规范 安全 漏洞 加密 签名 证书 密钥 网络 代理 端口 容器 集群 镜像 版本 依赖 打包 构建 编译
""".split()

_STOP = {
    w
    for w in """
the and for you are with this that from have not but can will what when how why where which who your all any use using used make made
please thanks thank just like into than then them they their there here also only some more most very want need help does did doing done
let lets get got its it's should would could about after before again new one two file files code line lines run running work working
true false null none yes now see look check add update change changes set read write create show output input error errors message
claude-code user users system tool tools result results content text type types value values name names data default following current
https http www com org net html json md txt png jpg localhost
in on at by is it or as an be to of if so do no we me my our us he she his her him was were been being has had am may might must shall
request requests instruction instructions context task tasks step steps note notes reply respond response answer question questions
via per etc eg ie vs one each every other another same such both few many much own out up down off over under again further once
don't can't won't isn't it's i'm you're that's there's what's let's i'll we'll you'll wasn't aren't doesn't didn't
still even well back way thing things something anything nothing everything time times today now first last next done sure okay ok
btw fyi archives archive documents document mentioned image images attachment attachments attached screenshot screenshots pasted paste link links
distinguish var folder folders directory path paths string number list item items object array function method class
summary summarize session sessions message messages conversation chat said says say tell told ask asked think know mean means
""".split()
}
_SHORT_OK = {"ai", "ui", "ux", "pr", "mr", "ci", "cd", "db", "go", "js", "ts", "qa", "k8s", "ml", "os", "ip", "id"}

_EN_WORD = re.compile(r"[A-Za-z][A-Za-z0-9+#.\-]{1,24}")


def extract_keywords(texts: list[str], sensitive: set[str], limit: int = 24) -> list[dict]:
    """Count recurring terms across user prompts.

    Each keyword is flagged generic when it belongs to the built-in tech
    vocabulary; everything else may be a project, company or person name and
    is marked sensitive so the page can hide it.
    """
    counts: Counter[str] = Counter()
    for t in texts:
        seen: set[str] = set()
        for m in _EN_WORD.findall(t):
            w = m.strip(".-").lower()
            if (len(w) < 3 and w not in _SHORT_OK) or w in _STOP or w.isdigit() or re.fullmatch(r"[0-9a-f]{6,}", w):
                continue
            if "/" in w or w.count(".") > 1:
                continue
            if sum(ch.isdigit() for ch in w) >= 3 and len(w) > 6:
                continue
            seen.add(w)
        for term in CN_TERMS:
            if term in t:
                seen.add(term)
        counts.update(seen)
    out = []
    for word, n in counts.most_common(limit * 8):
        if n < 2:
            break
        generic = word in GENERIC_TERMS or word in CN_TERMS
        if word in sensitive:
            generic = False
        out.append({"word": word, "count": n, "generic": generic})
        if len(out) >= limit * 4:
            break
    generic_items = [k for k in out if k["generic"]][:limit]
    other_items = [k for k in out if not k["generic"]][: max(6, limit // 3)]
    return sorted(generic_items + other_items, key=lambda k: -k["count"])


THANKS = re.compile(r"谢谢|感谢|多谢|thx|thanks|thank you|辛苦了|太棒了|好的谢谢|nice|awesome|great job|牛", re.I)
NEGATE = re.compile(r"不对|错了|不是这样|不行|还是不|又错|你错|搞错|重来|wrong|incorrect|that's not|not what i|still (broken|not|fail)|revert|撤回|回滚", re.I)
CONTINUE = re.compile(r"^(继续|continue|go on|go ahead|接着|keep going|下一步|next|yes|y|ok|好的|好|可以|行|嗯|1)[。.!！]?$", re.I)
ANGRY = re.compile(r"卧槽|我靠|wtf|离谱|无语|服了|气死|崩溃|搞什么|垃圾|\?{3,}|？{3,}|!{3,}|！{3,}", re.I)


COMMON_EN = set("""
a an the and or but if then else of to in on at by for with from into onto over under about after before again
is are was were be been being am do does did done have has had can could will would should may might must shall
i you he she it we they me my our your his her its their this that these those what which who whom whose when where why how
not no yes all any some more most less many much few each every other another same new old good bad big small first last next
make made get got set put add fix use run test check find show see look read write update change move remove delete create build
open close start stop send reply ask answer help try keep give take let need want like know think say tell call
plan plans planning task tasks job jobs work issue issues ticket bug bugs error errors log logs case cases card cards list
data report reports review result results status progress note notes idea ideas question questions problem summary
file files folder code line lines page pages app apps tool tools model models agent agents prompt prompts skill skills
chat chats session sessions thread threads message messages user users team teams project projects meeting meetings
daily weekly monthly morning night today tomorrow time date day days week month year
design flow flows step steps setup config default mode modes test tests version release deploy server client web mobile
observability use usage scheduled discussion background contribution contributions hello hi hey thanks please
import export sync search fetch browser terminal command commands window windows tab tabs feature features
""".split())

_MASK = "××"
_PRIVATE = re.compile(r"离职|辞职|裁员|工资|薪|社保|个税|报税|税务|居民|签证|绿卡|体检|医院|看病|病|药|怀孕|离婚|恋爱|分手|相亲|约会|密码|账号|身份证|护照|银行卡|信用卡|借钱|贷款|欠款|porn|sex|nsfw|成人|色情|约炮|赌|毒|hack|破解|盗", re.I)
_URL = re.compile(r"https?://\S+|www\.\S+", re.I)
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
_AT = re.compile(r"@[\w.-]+")
_LONGNUM = re.compile(r"\d{4,}")
_TICK = re.compile(r"`[^`]*`")
_EN_TOKEN = re.compile(r"[A-Za-z][A-Za-z0-9_.+#-]*")
_PREFIX = re.compile(r"^\s*(btw|fyi)\s*[:：]\s*", re.I)
_SUFFIX = re.compile(r"\s*[（(](fork|从 \w+ 导入|导入)[）)]", re.I)


def sanitize_title(title: str, sensitive: set[str]) -> str:
    """Mask names, project terms, ids, links and other identifying bits in a session title.

    Returns an empty string when almost nothing meaningful survives masking.
    """
    t = clean_prompt(title)
    if _PRIVATE.search(t):
        return ""
    t = _PREFIX.sub("", t)
    t = _SUFFIX.sub("", t).strip()
    if not t:
        return ""
    t = _URL.sub(_MASK, t)
    t = _EMAIL.sub(_MASK, t)
    t = _AT.sub("@" + _MASK, t)
    t = _TICK.sub(_MASK, t)
    t = _LONGNUM.sub(_MASK, t)
    for term in sorted((x for x in sensitive if len(x) >= 2 and not x.isascii()), key=len, reverse=True):
        t = t.replace(term, _MASK)

    def en(m: re.Match) -> str:
        w = m.group(0)
        low = w.lower().strip(".-_")
        if low in sensitive:
            return _MASK
        if low in GENERIC_TERMS or low in COMMON_EN:
            return w
        if w.isupper() and len(w) <= 3:
            return w
        return _MASK

    t = _EN_TOKEN.sub(en, t)
    t = re.sub(r"(××[\s/_\-.·]*)+××", _MASK, t)
    t = re.sub(r"\s+", " ", t).strip()
    meaningful = re.sub(r"××|[\W_\d]", "", t)
    if len(meaningful) < 3 or len(t) - len(meaningful) > len(meaningful) * 2.5:
        return ""
    return t[:36]
