# -*- coding: utf-8 -*-
"""
眼药水药物研发情报看板 v2 —— 主题配置。

数据源分层（v2）：
  主证据（MedEvidence 体系，全部带编号来源索引）：
    - PubTator 3      文献（PMID + 实体标注）      → pt_query
    - ClinicalTrials  临床试验（NCT）              → ct_cond + ct_term（cond 锚定病种，防跑偏）
    - OpenTargets     靶点-疾病-药物（含临床阶段）  → genes
  补充：
    - Tavily          新闻情报（仅作补充，明确标注）→ news_queries

每个主题的 AI 结论强制引用上述来源编号，构建时做引用校验（防幻觉编号）。
"""

TOPICS = [
    {
        "id": "myopia_atropine",
        "title": "儿童青少年近视防控：低浓度阿托品滴眼液",
        "subtitle": "Low-dose atropine eye drops for myopia control in children",
        "genes": ["CHRM3"],
        "pt_query": "atropine eye drops myopia control children randomized trial",
        "news_queries": [
            "atropine eye drops myopia",
            "low-dose atropine myopia children trial",
            "低浓度阿托品 滴眼液 近视",
        ],
        "news_days": 120,
        "ct_cond": "Myopia",
        "ct_term": "atropine eye drops",
    },
    {
        "id": "dry_eye_drop",
        "title": "干眼症眼药水：抗炎与促分泌新药",
        "subtitle": "Dry eye disease eye drops: anti-inflammatory and secretagogue agents",
        "genes": ["TNF", "IL6"],
        "pt_query": "dry eye disease eye drops anti-inflammatory secretagogue clinical trial",
        "news_queries": [
            "dry eye disease eye drops clinical trial",
            "dry eye treatment cyclosporine lifitegrast perfluorohexyloctane",
            "干眼症 眼药水 新药",
        ],
        "news_days": 120,
        "ct_cond": "Dry Eye Syndromes",
        "ct_term": "cyclosporine OR lifitegrast OR perfluorohexyloctane OR diquafosol OR rebamipide",
    },
    {
        "id": "glaucoma_drop",
        "title": "青光眼降眼压滴眼液：前列腺素与 ROCK 抑制剂",
        "subtitle": "Glaucoma IOP-lowering eye drops: prostaglandin analogues and ROCK inhibitors",
        "genes": ["ROCK1", "PTGFR"],
        "pt_query": "glaucoma latanoprost netarsudil ROCK inhibitor intraocular pressure trial",
        "news_queries": [
            "glaucoma eye drops ROCK inhibitor latanoprost",
            "glaucoma topical therapy new drug trial",
            "青光眼 滴眼液 新药 降眼压",
        ],
        "news_days": 120,
        "ct_cond": "Glaucoma",
        "ct_term": "latanoprost OR netarsudil OR prostaglandin OR ROCK inhibitor",
    },
    {
        "id": "presbyopia_drop",
        "title": "老视（老花眼）滴眼液：缩瞳剂与调节恢复",
        "subtitle": "Presbyopia eye drops: miotics and accommodation restoration",
        "genes": ["CHRM2"],
        "pt_query": "presbyopia pilocarpine aceclidine eye drops clinical trial",
        "news_queries": [
            "presbyopia eye drops pilocarpine",
            "presbyopia eye drop FDA approval",
            "老视 老花眼 滴眼液 新药",
        ],
        "news_days": 120,
        "ct_cond": "Presbyopia",
        "ct_term": "pilocarpine OR aceclidine",
    },
]

# ═══════════════════════ 年度学术会议库（新药疗效临床试验报道汇总） ═══════════════════════
# 设计说明：
#   - 每年每个大会一条；build 时自动生成"会议速递"主题卡（关键试验结果表 + 会议报道汇总）。
#   - anchor_ym 是会议内容所属年月：时间筛选按它整卡纳入/排除，避免 9 月筛选带出 10 月会议内容。
#   - 历史会议（距今超过 refresh_after_days）会直接复用最近归档里的结果，不再重复抓取，节省额度。
#   - 新增会议只需照格式追加一条；expected_trials 可选（用于缺口补搜，成本较高，建议只给当期大会）。
CONFERENCES = []


DASHBOARD = {
    "title": "眼药水药物研发情报看板",
    "subtitle": "滴眼液在研管线 · 试验/文献/靶点 · 来源可追溯",
    "author": "AImednews",
    # 署名与许可（CC BY-NC 4.0 要求随生成物传播，勿删）
    "attribution": "© 2026 Chris Lou · CC BY-NC 4.0 非商业许可 · "
                   "引用请注明出处 · loujiacheng1986@foxmail.com",
    "default_days": 21,
    "search_depth": "advanced",   # Tavily: basic=1 credit/次, advanced=2 credits/次
    "top_news_per_topic": 5,      # Tavily 为补充源，数量受控
    "max_trials_per_topic": 8,
    "max_papers_display": 6,      # 展示篇数（检索更多后按年份取最新）
    "max_papers_search": 12,
}
