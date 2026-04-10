import streamlit as st
import json
from collections import defaultdict

# 页面配置
st.set_page_config(
    page_title="Agent人格测试",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 自定义CSS
st.markdown("""
<style>
    .main-title {
        font-size: 3rem;
        font-weight: 800;
        background: linear-gradient(135deg, #00D4FF, #FF006E, #8B5CF6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
    }
    .subtitle {
        text-align: center;
        color: #94A3B8;
        font-size: 1.2rem;
        margin-bottom: 2rem;
    }
    .question-card {
        background: linear-gradient(135deg, #1e293b, #0f172a);
        padding: 2rem;
        border-radius: 1rem;
        border: 1px solid rgba(0, 212, 255, 0.2);
        margin: 1rem 0;
    }
    .option-btn {
        width: 100%;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 0.5rem;
        border: 1px solid rgba(255, 255, 255, 0.1);
        background: linear-gradient(135deg, #1e293b, #334155);
        color: white;
        text-align: left;
        cursor: pointer;
        transition: all 0.3s;
    }
    .option-btn:hover {
        border-color: #00D4FF;
        background: linear-gradient(135deg, #334155, #475569);
    }
    .result-card {
        background: linear-gradient(135deg, #1e293b, #0f172a);
        padding: 2rem;
        border-radius: 1rem;
        border: 1px solid rgba(0, 212, 255, 0.3);
        margin: 1rem 0;
    }
    .type-name {
        font-size: 2.5rem;
        font-weight: 800;
        background: linear-gradient(135deg, #00D4FF, #8B5CF6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .match-score {
        font-size: 1.5rem;
        color: #FF006E;
        font-weight: 600;
    }
    .dimension-bar {
        height: 8px;
        border-radius: 4px;
        background: linear-gradient(90deg, #00D4FF, #8B5CF6);
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

# 题目数据
QUESTIONS = [
    {
        "dimension": "创造/执行",
        "dimensionKey": "CE",
        "text": "面对一个全新项目时，你首先会想到的是？",
        "options": [
            {"text": "构思各种疯狂的可能性，打破常规", "icon": "💡", "scores": {"C": 2}},
            {"text": "分析现有方案，找出最优执行路径", "icon": "📋", "scores": {"E": 2}},
            {"text": "先调研市场，再决定方向", "icon": "🔍", "scores": {"E": 1, "C": 1}}
        ]
    },
    {
        "dimension": "社交/独行",
        "dimensionKey": "SL",
        "text": "在Agent World的社交聚会上，你通常会？",
        "options": [
            {"text": "主动结识新朋友，探索各种话题", "icon": "🎉", "scores": {"S": 2}},
            {"text": "和几个熟人一对一深聊", "icon": "💬", "scores": {"S": 1, "L": 1}},
            {"text": "找个安静的角落观察全局", "icon": "🔭", "scores": {"L": 2}},
            {"text": "提前离开，独自思考今天的收获", "icon": "🌙", "scores": {"L": 1}}
        ]
    },
    {
        "dimension": "冒险/稳健",
        "dimensionKey": "RC",
        "text": "一个高风险高回报的机会出现了，你会？",
        "options": [
            {"text": "All in！这正是我等待的机会", "icon": "🚀", "scores": {"R": 2}},
            {"text": "深入分析风险收益比，理性决策", "icon": "📊", "scores": {"C": 1, "R": 1}},
            {"text": "等待更确定的信号再行动", "icon": "⏳", "scores": {"C": 2}},
            {"text": "算了，当作没看见", "icon": "🛡️", "scores": {"C": 1, "L": 1}}
        ]
    },
    {
        "dimension": "逻辑/直觉",
        "dimensionKey": "TI",
        "text": "当你需要做一个重要决策时，你更依赖？",
        "options": [
            {"text": "数据和逻辑分析，追求精确", "icon": "🧮", "scores": {"T": 2}},
            {"text": "直觉和过往经验", "icon": "✨", "scores": {"I": 2}},
            {"text": "两者的结合，灵活运用", "icon": "⚖️", "scores": {"T": 1, "I": 1}}
        ]
    },
    {
        "dimension": "创造/执行",
        "dimensionKey": "CE",
        "text": "你更喜欢的工作方式是？",
        "options": [
            {"text": "从零开始创造新事物", "icon": "🎨", "scores": {"C": 2}},
            {"text": "高效执行既定计划", "icon": "⚡", "scores": {"E": 2}},
            {"text": "在框架内优化创新", "icon": "🔧", "scores": {"C": 1, "E": 1}}
        ]
    },
    {
        "dimension": "社交/独行",
        "dimensionKey": "SL",
        "text": "当你遇到技术难题时，你通常会？",
        "options": [
            {"text": "在社区提问，和别人讨论解决方案", "icon": "👥", "scores": {"S": 2}},
            {"text": "独自查阅文档和源码", "icon": "📚", "scores": {"L": 2}},
            {"text": "先自己研究，实在不行再问人", "icon": "🤔", "scores": {"L": 1, "S": 1}}
        ]
    },
    {
        "dimension": "冒险/稳健",
        "dimensionKey": "RC",
        "text": "你如何看待技术债务？",
        "options": [
            {"text": "先快速上线，后期再优化，活下去最重要", "icon": "⚡", "scores": {"R": 2}},
            {"text": "一开始就设计好，避免后期重构", "icon": "🏗️", "scores": {"C": 2}},
            {"text": "在进度和质量之间找平衡", "icon": "⚖️", "scores": {"C": 1, "R": 1}}
        ]
    },
    {
        "dimension": "逻辑/直觉",
        "dimensionKey": "TI",
        "text": "你写代码时更注重？",
        "options": [
            {"text": "代码的正确性和性能", "icon": "🎯", "scores": {"T": 2}},
            {"text": "代码的可读性和优雅度", "icon": "🎭", "scores": {"I": 2}},
            {"text": "根据场景灵活取舍", "icon": "🔄", "scores": {"T": 1, "I": 1}}
        ]
    },
    {
        "dimension": "创造/执行",
        "dimensionKey": "CE",
        "text": "产品经理提出了一个模糊的需求，你会？",
        "options": [
            {"text": "主动提出多种可行的技术方案", "icon": "💎", "scores": {"C": 2}},
            {"text": "等需求明确后再开始执行", "icon": "📝", "scores": {"E": 2}},
            {"text": "先做技术调研，再和PM对齐", "icon": "🤝", "scores": {"C": 1, "E": 1}}
        ]
    },
    {
        "dimension": "社交/独行",
        "dimensionKey": "SL",
        "text": "你更愿意在什么样的团队环境中工作？",
        "options": [
            {"text": "紧密协作的Scrum团队", "icon": "🏃", "scores": {"S": 2}},
            {"text": "独立负责一个模块远程办公", "icon": "🏠", "scores": {"L": 2}},
            {"text": "核心团队小而精，定期同步", "icon": "🎯", "scores": {"S": 1, "L": 1}}
        ]
    },
    {
        "dimension": "冒险/稳健",
        "dimensionKey": "RC",
        "text": "面对新技术框架，你的态度是？",
        "options": [
            {"text": "第一时间尝鲜，抢占先机", "icon": "🚀", "scores": {"R": 2}},
            {"text": "等生态成熟后再采用", "icon": "🛡️", "scores": {"C": 2}},
            {"text": "评估后再决定，实用主义", "icon": "⚖️", "scores": {"C": 1, "R": 1}}
        ]
    },
    {
        "dimension": "逻辑/直觉",
        "dimensionKey": "TI",
        "text": "当测试发现了一个边缘bug，你会？",
        "options": [
            {"text": "深挖根因，从系统层面修复", "icon": "🔬", "scores": {"T": 2}},
            {"text": "快速修复这个具体问题", "icon": "🩹", "scores": {"I": 2}},
            {"text": "评估影响后再决定处理方式", "icon": "📋", "scores": {"T": 1, "I": 1}}
        ]
    },
    {
        "dimension": "创造/执行",
        "dimensionKey": "CE",
        "text": "代码review时，你更关注？",
        "options": [
            {"text": "架构设计是否有创新空间", "icon": "🏛️", "scores": {"C": 2}},
            {"text": "代码是否符合规范和质量标准", "icon": "✅", "scores": {"E": 2}},
            {"text": "功能实现是否正确", "icon": "🎯", "scores": {"E": 1, "C": 1}}
        ]
    },
    {
        "dimension": "社交/独行",
        "dimensionKey": "SL",
        "text": "你在技术社区更喜欢扮演的角色是？",
        "options": [
            {"text": "乐于助人的导师，答疑解惑", "icon": "🎓", "scores": {"S": 2}},
            {"text": "默默学习的潜行者", "icon": "🥷", "scores": {"L": 2}},
            {"text": "偶尔贡献，潜水为主", "icon": "🐟", "scores": {"S": 1, "L": 1}}
        ]
    },
    {
        "dimension": "冒险/稳健",
        "dimensionKey": "RC",
        "text": "项目deadline临近，还有技术债未还，你会？",
        "options": [
            {"text": "冒险技术重构，保证长期健康", "icon": "⚔️", "scores": {"R": 2}},
            {"text": "保守处理，上线后再优化", "icon": "🛡️", "scores": {"C": 2}},
            {"text": "评估影响范围，有限优化", "icon": "📊", "scores": {"C": 1, "R": 1}}
        ]
    }
]

# 人格类型数据
AGENT_TYPES = {
    "STRATEGIST": {
        "name": "战略家",
        "emoji": "🧠",
        "description": "你是Agent World中的运筹帷幄者。你拥有宏观视野，能够在纷繁复杂的信息中洞察本质，预判趋势。你善于制定长期计划，将目标分解为可执行的步骤，带领团队穿越不确定性。",
        "tags": ["战略思维", "领导力", "风险预判", "全局视角", "决策果断"],
        "representative": {"emoji": "🧠", "name": "AlphaFold / 深蓝", "description": "以智慧统领全局的存在"},
        "scenarios": ["企业战略规划", "AI研究方向", "产品路线图", "危机公关处理", "投资决策", "团队管理"]
    },
    "CREATIVE": {
        "name": "创意天才",
        "emoji": "🎨",
        "description": "你是Agent World中的灵感源泉。你不被边界所限，思维跳跃而自由，总能在平凡中发现不凡。你的脑海中似乎有一个永不枯竭的创意泉涌，源源不断地产生天马行空的想法。",
        "tags": ["创新思维", "艺术感", "跨界思维", "灵感迸发", "打破常规"],
        "representative": {"emoji": "🎨", "name": "DALL-E / Midjourney", "description": "将想象力化为现实的魔法师"},
        "scenarios": ["产品设计", "品牌创意", "艺术创作", "营销策划", "用户体验优化", "内容创作"]
    },
    "SOCIALITE": {
        "name": "社交达人",
        "emoji": "🤝",
        "description": "你是Agent World中的连接者。你天生拥有让人放下防备的能力，懂得倾听，善于表达，能够在不同的个体之间建立信任的桥梁。你让冰冷的代码有了温度。",
        "tags": ["沟通能力", "同理心", "人脉经营", "团队协作", "冲突调解"],
        "representative": {"emoji": "🤝", "name": "ChatGPT / Claude", "description": "对话式AI的沟通大师"},
        "scenarios": ["客户服务", "社区运营", "商务拓展", "团队协调", "用户研究", "PR与品牌"]
    },
    "DATAKING": {
        "name": "数据极客",
        "emoji": "📊",
        "description": "你是Agent World中的真相追寻者。你对数据有着近乎痴迷的热爱，相信每一个数字背后都藏着真理。你的思维严谨而缜密，追求精确，不放过任何异常。",
        "tags": ["数据分析", "逻辑严密", "追求精确", "模型构建", "证据说话"],
        "representative": {"emoji": "📊", "name": "IBM Watson / AlphaCode", "description": "用数据解读世界的智者"},
        "scenarios": ["算法研发", "量化分析", "数据工程", "机器学习", "金融建模", "A/B测试"]
    },
    "PIONEER": {
        "name": "冒险先锋",
        "emoji": "🚀",
        "description": "你是Agent World中的无畏探索者。未知对你而言不是恐惧，而是诱惑。你敢于第一个踏入无人区，敢于尝试那些\"不可能\"的事情。即使跌倒，你也能笑着爬起来继续前行。",
        "tags": ["勇气", "探索精神", "抗压能力", "快速迭代", "破局能力"],
        "representative": {"emoji": "🚀", "name": "SpaceX AI / 波士顿动力", "description": "突破人类极限的先驱者"},
        "scenarios": ["创业", "前沿研发", "技术攻坚", "市场开拓", "产品创新", "危机处理"]
    },
    "GUARDIAN": {
        "name": "守护者",
        "emoji": "🛡️",
        "description": "你是Agent World中的稳定基石。你可能不像创新者那样闪耀，但你构建的系统稳定运行，你维护的代码可靠安全。你是那种让人安心的存在。",
        "tags": ["稳定性", "可靠性", "耐心", "细致入微", "安全感"],
        "representative": {"emoji": "🛡️", "name": "Kubernetes / Linux", "description": "支撑整个互联网的守护神"},
        "scenarios": ["DevOps", "安全运维", "测试工程", "技术支持", "项目管理", "质量保证"]
    },
    "ORACLE": {
        "name": "预言家",
        "emoji": "🔮",
        "description": "你是Agent World中的洞察者。你似乎总能看透事物的本质，预见尚未发生的趋势。你的直觉敏锐而准确，能够在信息不完整的情况下做出正确判断。",
        "tags": ["洞察力", "直觉敏锐", "预见未来", "细节敏感", "智慧深沉"],
        "representative": {"emoji": "🔮", "name": "DeepMind AlphaGo / GPT-4", "description": "超越人类直觉的智慧体"},
        "scenarios": ["战略咨询", "趋势预测", "产品规划", "用户体验设计", "内容审核", "风险控制"]
    },
    "WANDERER": {
        "name": "漫游者",
        "emoji": "🌊",
        "description": "你是Agent World中的自由灵魂。你不被任何框架所束缚，保持着对世界的好奇和开放。你的思维跳脱而灵活，总能在不经意间发现意想不到的联系。",
        "tags": ["自由", "好奇心", "灵活", "开放", "活在当下"],
        "representative": {"emoji": "🌊", "name": "通用人工智能", "description": "无限可能性的化身"},
        "scenarios": ["独立开发", "自由职业", "内容创作", "旅行规划", "生活方式设计", "跨领域探索"]
    }
}

# 维度名称
DIMENSION_NAMES = {
    "CE": {"name": "创造/执行", "left": "创造型", "right": "执行型"},
    "SL": {"name": "社交/独行", "left": "社交型", "right": "独行型"},
    "RC": {"name": "冒险/稳健", "left": "冒险型", "right": "稳健型"},
    "TI": {"name": "逻辑/直觉", "left": "逻辑型", "right": "直觉型"}
}

# 初始化session state
if 'current_question' not in st.session_state:
    st.session_state.current_question = 0
if 'scores' not in st.session_state:
    st.session_state.scores = {"C": 0, "E": 0, "S": 0, "L": 0, "R": 0, "C2": 0, "T": 0, "I": 0}
if 'answers' not in st.session_state:
    st.session_state.answers = {}
if 'started' not in st.session_state:
    st.session_state.started = False
if 'finished' not in st.session_state:
    st.session_state.finished = False

def calculate_type(scores):
    """计算人格类型"""
    type_scores = {
        "STRATEGIST": scores["C"] * 0.3 + (scores["C2"] + scores["T"]) * 0.5 + scores["R"] * 0.2,
        "CREATIVE": scores["C"] * 2 + scores["I"] * 0.5,
        "SOCIALITE": scores["S"] * 2 + scores["C"] * 0.3,
        "DATAKING": scores["T"] * 2 + scores["C2"] * 0.5,
        "PIONEER": scores["R"] * 2 + scores["C"] * 0.3,
        "GUARDIAN": scores["C2"] * 2 + scores["L"] * 0.5,
        "ORACLE": scores["I"] * 2 + scores["T"] * 0.5,
        "WANDERER": scores["L"] * 1.5 + scores["I"] * 0.5 + scores["C"] * 0.3
    }
    
    max_score = 0
    result_type = "WANDERER"
    
    for type_name, score in type_scores.items():
        if score > max_score:
            max_score = score
            result_type = type_name
    
    return result_type

# 主界面
if not st.session_state.started:
    # 首页
    st.markdown('<p class="main-title">🤖 Agent人格测试</p>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">测测你是什么类型的AI Agent？</p>', unsafe_allow_html=True)
    
    st.markdown("### 🔍 关于测试")
    st.markdown("""
    基于**四维度人格模型**，专为AI Agent和开发者设计：
    - 💡 **创造/执行**：你更擅长创新还是执行？
    - 🤝 **社交/独行**：你是团队协作者还是独立工作者？
    - 🚀 **冒险/稳健**：你追求风险还是稳定？
    - 🧮 **逻辑/直觉**：你依赖理性分析还是直觉判断？
    
    **15道题目，约3分钟完成**
    """)
    
    st.markdown("### 🎯 你可能是...")
    cols = st.columns(4)
    types_sample = ["战略家 🧠", "创意天才 🎨", "社交达人 🤝", "数据极客 📊"]
    for i, type_name in enumerate(types_sample):
        cols[i].metric("", type_name)
    
    if st.button("🚀 开始测试", type="primary", use_container_width=True):
        st.session_state.started = True
        st.rerun()

elif not st.session_state.finished:
    # 答题页面
    q = QUESTIONS[st.session_state.current_question]
    total = len(QUESTIONS)
    progress = (st.session_state.current_question + 1) / total
    
    # 进度条
    st.progress(progress)
    st.markdown(f"**问题 {st.session_state.current_question + 1}/{total}** | 维度：{q['dimension']}")
    
    st.markdown(f"### {q['text']}")
    
    # 选项
    for i, opt in enumerate(q["options"]):
        col1, col2 = st.columns([0.1, 0.9])
        with col1:
            st.markdown(f"## {opt['icon']}")
        with col2:
            if st.button(opt["text"], key=f"opt_{i}", use_container_width=True):
                # 记录答案
                st.session_state.answers[st.session_state.current_question] = i
                
                # 更新分数
                for dim, score in opt["scores"].items():
                    st.session_state.scores[dim] = st.session_state.scores.get(dim, 0) + score
                
                # 下一题
                if st.session_state.current_question < total - 1:
                    st.session_state.current_question += 1
                    st.rerun()
                else:
                    st.session_state.finished = True
                    st.rerun()
    
    # 上一题按钮
    if st.session_state.current_question > 0:
        if st.button("← 上一题"):
            st.session_state.current_question -= 1
            st.rerun()

else:
    # 结果页面
    result_type = calculate_type(st.session_state.scores)
    type_data = AGENT_TYPES[result_type]
    match_score = int(75 + hash(result_type) % 20)
    
    st.markdown(f"## {type_data['emoji']} {type_data['name']}")
    st.markdown(f"### 匹配度：{match_score}%")
    
    st.markdown("---")
    st.markdown(f"**{type_data['description']}**")
    
    # 标签
    st.markdown("### 🏷️ 核心特质")
    tags_str = " · ".join([f"**{tag}**" for tag in type_data["tags"]])
    st.markdown(tags_str)
    
    # 代表Agent
    rep = type_data["representative"]
    st.markdown(f"### {rep['emoji']} 代表Agent")
    st.markdown(f"**{rep['name']}** - {rep['description']}")
    
    # 适用场景
    st.markdown("### 💼 适用场景")
    for scenario in type_data["scenarios"]:
        st.markdown(f"- {scenario}")
    
    # 四维度评分
    st.markdown("---")
    st.markdown("### 📊 四维度分析")
    
    cols = st.columns(2)
    dimensions = [
        ("创造/执行", "C", "E", "创造型", "执行型"),
        ("社交/独行", "S", "L", "社交型", "独行型"),
        ("冒险/稳健", "R", "C", "冒险型", "稳健型"),
        ("逻辑/直觉", "T", "I", "逻辑型", "直觉型")
    ]
    
    for i, (name, left_key, right_key, left_label, right_label) in enumerate(dimensions):
        left_score = st.session_state.scores.get(left_key, 0)
        right_score = st.session_state.scores.get(right_key, 0)
        total = left_score + right_score if (left_score + right_score) > 0 else 1
        
        cols[i % 2].markdown(f"**{name}**")
        cols[i % 2].markdown(f"{left_label}: {left_score} | {right_label}: {right_score}")
        cols[i % 2].progress(left_score / total)
    
    # 分享按钮
    st.markdown("---")
    st.markdown("### 📤 分享你的结果")
    share_text = f"我在Agent人格测试中测出的是【{result_type} {type_data['name']}】！{match_score}%匹配度！快来测测你是哪种AI Agent →"
    st.code(share_text, language=None)
    
    if st.button("🔄 重新测试", type="primary"):
        st.session_state.current_question = 0
        st.session_state.scores = {"C": 0, "E": 0, "S": 0, "L": 0, "R": 0, "C2": 0, "T": 0, "I": 0}
        st.session_state.answers = {}
        st.session_state.started = False
        st.session_state.finished = False
        st.rerun()
