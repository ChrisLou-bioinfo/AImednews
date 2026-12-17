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
    - 离线专利数据库   已抓取的专利库（adc.chrisapp.xyz:50004/patent）→ patent_queries
                      只收录标题/摘要明确指向该主题的专利，法律状态为库内字段，非穷尽

每个主题的 AI 结论强制引用上述来源编号，构建时做引用校验（防幻觉编号）。
"""
import os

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
        "patent_empty_hint": "离线专利库中未检索到阿托品/近视防控（myopia、atropine、muscarinic 等）直接相关专利；"
                             "库以肿瘤领域为主，未检索到不代表不存在相关专利",
        "patent_queries": ["myopia", "myopia AND treatment", "myopia AND progression",
                           "atropine AND eye", "atropine AND ophthalmic"],
        "patent_must": ["myopia", "myopic", "axial length", "near-sighted", "nearsighted",
                        "pirenzepine", "7-methylxanthine"],
        "patent_boost": ["atropine", "muscarinic", "cycloplegia", "refractive error"],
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
        "patent_queries": ["dry eye", "dry eye AND treatment", "dry eye AND ophthalmic",
                           "keratoconjunctivitis sicca", "meibomian", "ocular surface",
                           "blepharitis", "dry-eye", "tear film"],
        "patent_must": ["dry eye", "dry-eye", "keratoconjunctivitis sicca", "tear film",
                        "meibomian", "ocular surface", "diquafosol", "rebamipide",
                        "lifitegrast", "perfluorohexyloctane", "blepharitis"],
        "patent_boost": ["cyclosporine", "tacrolimus", "inflammation", "secretagogue",
                         "tear substitute"],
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
        "patent_queries": ["glaucoma", "glaucoma AND treatment", "glaucoma AND ophthalmic",
                           "ocular hypertension", "intraocular pressure", "trabecular meshwork",
                           "latanoprost", "rho kinase"],
        "patent_must": ["glaucoma", "ocular hypertension", "intraocular pressure",
                        "trabecular meshwork"],
        "patent_boost": ["latanoprost", "netarsudil", "ripasudil", "rho kinase", "rock inhibitor",
                         "bimatoprost", "travoprost", "timolol", "brimonidine", "dorzolamide",
                         "brinzolamide", "prostaglandin"],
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
        "patent_queries": ["presbyopia", "presbyopia AND treatment", "presbyopia AND lens",
                           "pilocarpine", "presbyopic"],
        "patent_must": ["presbyopia", "presbyopic", "crystalline lens", "zonule",
                        "lens elasticity", "accommodation"],
        "patent_boost": ["pilocarpine", "aceclidine", "lens"],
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


# ═══════════════════════ 离线专利数据库（已抓取的专利语料） ═══════════════════════
# 来源：https://adc.chrisapp.xyz:50004/patent/ 的检索接口 /patent/api
#   GET /search?q=<全文检索式>&limit=N → 命中 pid 列表（FTS 匹配权利要求/说明书正文）
#   GET /detail?pid=<pid>&section=ab&chars=3000 → 标题/申请人/优先权日/法律状态/权利要求数/摘要
# 说明：该库以 ADC / 双抗 / CAR-T 等肿瘤领域为主，眼科专利覆盖稀疏；因此
#   - 只保留「标题或摘要明确出现主题病种词（patent_must）」的专利，宁缺毋滥；
#   - 结果标注为「补充层 · 非穷尽」，法律状态是库内字段，不代表已授权或可自由实施；
#   - 未检索到不代表不存在相关专利（myopia 主题当前即为空，看板如实显示空状态）。
PATENT_API_BASE = os.environ.get("PATENT_API_BASE",
                                 "https://adc.chrisapp.xyz:50004/patent/api")
PATENT_PORTAL = os.environ.get("PATENT_PORTAL",
                               "https://adc.chrisapp.xyz:50004/patent/")
PATENT_KIND = "专利数据库"
PATENT_MAX_PER_TOPIC = 30       # 每个主题最多展示的专利件数（只靠相关度门槛控噪，不再人为截断）
PATENT_SEARCH_LIMIT = 500       # 每条检索式取回的最大命中数（接口上限 500）
PATENT_MIN_SCORE = 3            # 相关度门槛：至少 1 个主题词出现在摘要，或 1 个主题词出现在标题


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
    "max_patents": PATENT_MAX_PER_TOPIC,
}
