"""
英语学习智能体 - 上海五四学制
功能：背单词、艾宾浩斯复习、词汇量测试、日常聊天
"""

import streamlit as st
import json
import random
from datetime import datetime, timedelta
import os

# 页面配置
st.set_page_config(
    page_title="英语学习小助手",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS样式
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1E88E5;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #43A047;
        margin-top: 1rem;
    }
    .word-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin: 1rem 0;
    }
    .word-text {
        font-size: 2.5rem;
        font-weight: bold;
    }
    .phonetic-text {
        font-size: 1.2rem;
        opacity: 0.9;
    }
    .meaning-text {
        font-size: 1.5rem;
        margin-top: 1rem;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    .warning-box {
        background-color: #fff3cd;
        border: 1px solid #ffeeba;
        color: #856404;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    .info-box {
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        color: #0c5460;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    .stat-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        text-align: center;
    }
    .stat-number {
        font-size: 2rem;
        font-weight: bold;
        color: #1E88E5;
    }
    .stat-label {
        color: #666;
        font-size: 0.9rem;
    }
</style>
""", unsafe_allow_html=True)

# 数据文件路径
DATA_DIR = "data"
VOCABULARY_FILE = "vocabulary.json"
USER_DATA_FILE = os.path.join(DATA_DIR, "user_data.json")

# 确保数据目录存在
os.makedirs(DATA_DIR, exist_ok=True)

# 加载单词库
@st.cache_data
def load_vocabulary():
    with open(VOCABULARY_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data['words']

# 加载用户数据
def load_user_data():
    if os.path.exists(USER_DATA_FILE):
        with open(USER_DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {
        "learned_words": {},  # 已学单词 {word: {first_learn: date, next_review: date, review_count: 0, correct_count: 0}}
        "difficult_words": [],  # 难词列表
        "test_history": [],  # 测试历史
        "total_study_days": 0,  # 总学习天数
        "last_study_date": None,  # 最后学习日期
        "chat_history": []  # 聊天历史
    }

# 保存用户数据
def save_user_data(data):
    with open(USER_DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# 艾宾浩斯遗忘曲线复习间隔（天）
EBBINGHAUS_INTERVALS = [1, 2, 4, 7, 15, 30]

def get_next_review_date(review_count):
    """根据艾宾浩斯遗忘曲线计算下次复习日期"""
    index = min(review_count, len(EBBINGHAUS_INTERVALS) - 1)
    return (datetime.now() + timedelta(days=EBBINGHAUS_INTERVALS[index])).strftime("%Y-%m-%d")

def get_words_for_review(user_data):
    """获取今天需要复习的单词"""
    today = datetime.now().strftime("%Y-%m-%d")
    review_words = []
    for word, info in user_data["learned_words"].items():
        if info.get("next_review", "") <= today:
            review_words.append(word)
    return review_words

# 初始化session state
if 'page' not in st.session_state:
    st.session_state.page = "主页"
if 'current_word' not in st.session_state:
    st.session_state.current_word = None
if 'quiz_mode' not in st.session_state:
    st.session_state.quiz_mode = None
if 'test_questions' not in st.session_state:
    st.session_state.test_questions = []
if 'test_index' not in st.session_state:
    st.session_state.test_index = 0
if 'test_score' not in st.session_state:
    st.session_state.test_score = 0
if 'chat_input' not in st.session_state:
    st.session_state.chat_input = ""

# 加载数据
vocabulary = load_vocabulary()
user_data = load_user_data()

# 侧边栏导航
st.sidebar.markdown("## 📚 导航菜单")
page = st.sidebar.radio(
    "选择功能",
    ["🏠 主页", "📖 背单词", "🔄 复习单词", "📝 词汇测试", "📊 学习统计", "💬 聊天助手"],
    key="nav"
)

# 根据选择更新页面
if page != st.session_state.page:
    st.session_state.page = page
    st.session_state.current_word = None
    st.session_state.quiz_mode = None

# ==================== 主页 ====================
if page == "🏠 主页":
    st.markdown("<h1 class='main-header'>🎓 英语学习小助手</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #666;'>上海五四学制 · 小学+初中英语单词学习系统</p>", unsafe_allow_html=True)
    
    st.markdown("---")
    
    # 统计卡片
    col1, col2, col3, col4 = st.columns(4)
    
    total_words = len(vocabulary)
    learned_count = len(user_data["learned_words"])
    review_today = len(get_words_for_review(user_data))
    difficult_count = len(user_data["difficult_words"])
    
    with col1:
        st.markdown(f"""
        <div class='stat-card'>
            <div class='stat-number'>{total_words}</div>
            <div class='stat-label'>单词总数</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class='stat-card'>
            <div class='stat-number'>{learned_count}</div>
            <div class='stat-label'>已学单词</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class='stat-card'>
            <div class='stat-number'>{review_today}</div>
            <div class='stat-label'>今日待复习</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class='stat-card'>
            <div class='stat-number'>{difficult_count}</div>
            <div class='stat-label'>难词本</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # 功能介绍
    st.markdown("<h2 class='sub-header'>✨ 功能特色</h2>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        ### 📖 背单词
        - 按年级分类学习
        - 支持多种学习模式
        - 实时显示进度
        
        ### 🔄 智能复习
        - 艾宾浩斯遗忘曲线算法
        - 自动安排复习计划
        - 难词标记功能
        """)
    
    with col2:
        st.markdown("""
        ### 📝 词汇测试
        - 词汇量评估
        - 随机测试模式
        - 成绩记录追踪
        
        ### 💬 聊天助手
        - 英语学习问答
        - 单词用法讲解
        - 学习建议指导
        """)
    
    # 快速开始
    st.markdown("---")
    st.markdown("<h2 class='sub-header'>🚀 快速开始</h2>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📖 开始背单词", use_container_width=True):
            st.session_state.page = "📖 背单词"
            st.rerun()
    
    with col2:
        if st.button("🔄 复习单词", use_container_width=True):
            st.session_state.page = "🔄 复习单词"
            st.rerun()
    
    with col3:
        if st.button("📝 词汇测试", use_container_width=True):
            st.session_state.page = "📝 词汇测试"
            st.rerun()

# ==================== 背单词 ====================
elif page == "📖 背单词":
    st.markdown("<h1 class='main-header'>📖 背单词</h1>", unsafe_allow_html=True)
    
    # 选择年级
    grades = ["全部", "一年级", "二年级", "三年级", "四年级", "五年级", "六年级", "七年级", "八年级", "九年级"]
    grade_map = {"全部": 0, "一年级": 1, "二年级": 2, "三年级": 3, "四年级": 4, "五年级": 5, 
                 "六年级": 6, "七年级": 7, "八年级": 8, "九年级": 9}
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        selected_grade = st.selectbox("选择年级", grades)
        grade_num = grade_map[selected_grade]
        
        # 筛选单词
        if grade_num == 0:
            filtered_words = vocabulary
        else:
            filtered_words = [w for w in vocabulary if w["grade"] == grade_num]
        
        st.info(f"共 {len(filtered_words)} 个单词")
        
        # 学习模式选择
        mode = st.radio("学习模式", ["卡片模式", "测试模式", "浏览模式"])
        
        if st.button("🔀 随机一个单词"):
            if filtered_words:
                st.session_state.current_word = random.choice(filtered_words)
            else:
                st.warning("该年级暂无单词")
    
    with col2:
        if mode == "卡片模式":
            if st.session_state.current_word:
                word = st.session_state.current_word
                
                # 单词卡片
                st.markdown(f"""
                <div class='word-card'>
                    <div class='word-text'>{word['word']}</div>
                    <div class='phonetic-text'>{word['phonetic']}</div>
                    <div class='meaning-text'>{word['pos']} {word['meaning']}</div>
                </div>
                """, unsafe_allow_html=True)
                
                # 操作按钮
                col_a, col_b, col_c = st.columns(3)
                
                with col_a:
                    if st.button("✅ 我记住了", use_container_width=True):
                        # 记录学习
                        word_text = word['word']
                        if word_text not in user_data["learned_words"]:
                            user_data["learned_words"][word_text] = {
                                "first_learn": datetime.now().strftime("%Y-%m-%d"),
                                "next_review": get_next_review_date(0),
                                "review_count": 0,
                                "correct_count": 1,
                                "word_info": word
                            }
                        save_user_data(user_data)
                        st.success("已记录学习进度！")
                        # 下一个单词
                        st.session_state.current_word = random.choice(filtered_words) if filtered_words else None
                        st.rerun()
                
                with col_b:
                    if st.button("❌ 还没记住", use_container_width=True):
                        # 添加到难词本
                        word_text = word['word']
                        if word_text not in user_data["difficult_words"]:
                            user_data["difficult_words"].append(word_text)
                            save_user_data(user_data)
                        st.warning("已添加到难词本，继续加油！")
                        st.session_state.current_word = random.choice(filtered_words) if filtered_words else None
                        st.rerun()
                
                with col_c:
                    if st.button("⏭️ 跳过", use_container_width=True):
                        st.session_state.current_word = random.choice(filtered_words) if filtered_words else None
                        st.rerun()
                
                # 单词详情
                with st.expander("📝 查看详情"):
                    st.write(f"**单词**: {word['word']}")
                    st.write(f"**音标**: {word['phonetic']}")
                    st.write(f"**词性**: {word['pos']}")
                    st.write(f"**释义**: {word['meaning']}")
                    st.write(f"**年级**: {word['grade']}")
                    st.write(f"**分类**: {word['category']}")
            else:
                st.info("👆 请选择年级后点击「随机一个单词」开始学习")
        
        elif mode == "测试模式":
            st.markdown("### 📝 单词测试")
            
            if st.button("开始测试", type="primary"):
                st.session_state.quiz_mode = "active"
                st.session_state.test_questions = random.sample(filtered_words, min(10, len(filtered_words)))
                st.session_state.test_index = 0
                st.session_state.test_score = 0
                st.rerun()
            
            if st.session_state.quiz_mode == "active" and st.session_state.test_questions:
                questions = st.session_state.test_questions
                idx = st.session_state.test_index
                
                if idx < len(questions):
                    current = questions[idx]
                    
                    st.markdown(f"**第 {idx + 1} / {len(questions)} 题**")
                    st.markdown(f"### {current['word']}")
                    st.markdown(f"*{current['phonetic']}*")
                    
                    # 生成选项
                    options = [current['meaning']]
                    other_words = [w for w in filtered_words if w['word'] != current['word']]
                    if len(other_words) >= 3:
                        for w in random.sample(other_words, 3):
                            options.append(w['meaning'])
                    else:
                        options.extend([w['meaning'] for w in other_words])
                    
                    random.shuffle(options)
                    
                    answer = st.radio("选择正确的意思：", options, key=f"q_{idx}")
                    
                    if st.button("确认答案", key=f"confirm_{idx}"):
                        if answer == current['meaning']:
                            st.success("✅ 正确！")
                            st.session_state.test_score += 1
                            # 记录学习
                            word_text = current['word']
                            if word_text not in user_data["learned_words"]:
                                user_data["learned_words"][word_text] = {
                                    "first_learn": datetime.now().strftime("%Y-%m-%d"),
                                    "next_review": get_next_review_date(0),
                                    "review_count": 0,
                                    "correct_count": 1,
                                    "word_info": current
                                }
                            save_user_data(user_data)
                        else:
                            st.error(f"❌ 错误！正确答案是：{current['meaning']}")
                            # 添加到难词本
                            if word_text not in user_data["difficult_words"]:
                                user_data["difficult_words"].append(current['word'])
                                save_user_data(user_data)
                        
                        st.session_state.test_index += 1
                        st.rerun()
                else:
                    # 测试结束
                    score = st.session_state.test_score
                    total = len(questions)
                    percentage = int(score / total * 100)
                    
                    st.markdown(f"""
                    <div class='success-box'>
                        <h2>🎉 测试完成！</h2>
                        <p>得分：{score} / {total} ({percentage}%)</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if st.button("再来一次"):
                        st.session_state.quiz_mode = None
                        st.rerun()
        
        elif mode == "浏览模式":
            # 单词列表
            for i, word in enumerate(filtered_words[:50]):  # 限制显示50个
                with st.container():
                    col_a, col_b = st.columns([1, 3])
                    with col_a:
                        st.markdown(f"**{word['word']}**")
                    with col_b:
                        st.markdown(f"{word['phonetic']} {word['pos']} {word['meaning']}")
                if i < len(filtered_words) - 1:
                    st.divider()

# ==================== 复习单词 ====================
elif page == "🔄 复习单词":
    st.markdown("<h1 class='main-header'>🔄 复习单词</h1>", unsafe_allow_html=True)
    
    # 获取待复习单词
    review_words = get_words_for_review(user_data)
    
    if not review_words:
        st.markdown("""
        <div class='success-box'>
            <h3>🎉 太棒了！</h3>
            <p>今天没有需要复习的单词，继续保持！</p>
        </div>
        """, unsafe_allow_html=True)
        
        # 显示已学单词统计
        st.markdown("### 📊 学习进度")
        
        if user_data["learned_words"]:
            # 按复习次数分组
            review_counts = {}
            for word, info in user_data["learned_words"].items():
                count = info.get("review_count", 0)
                if count not in review_counts:
                    review_counts[count] = 0
                review_counts[count] += 1
            
            for count, num in sorted(review_counts.items()):
                st.write(f"复习 {count} 次：{num} 个单词")
    
    else:
        st.markdown(f"""
        <div class='warning-box'>
            <h3>📝 今日复习任务</h3>
            <p>共有 <strong>{len(review_words)}</strong> 个单词需要复习</p>
        </div>
        """, unsafe_allow_html=True)
        
        # 开始复习按钮
        if 'review_index' not in st.session_state:
            st.session_state.review_index = 0
        
        if st.session_state.review_index < len(review_words):
            current_word_text = review_words[st.session_state.review_index]
            current_word = user_data["learned_words"].get(current_word_text, {}).get("word_info", {})
            
            if current_word:
                # 显示单词卡片
                st.markdown(f"""
                <div class='word-card'>
                    <div class='word-text'>{current_word.get('word', current_word_text)}</div>
                    <div class='phonetic-text'>{current_word.get('phonetic', '')}</div>
                </div>
                """, unsafe_allow_html=True)
                
                # 显示选项
                show_meaning = st.checkbox("显示释义")
                if show_meaning:
                    st.markdown(f"### {current_word.get('pos', '')} {current_word.get('meaning', '')}")
                
                # 操作按钮
                col1, col2 = st.columns(2)
                
                with col1:
                    if st.button("✅ 记住了", use_container_width=True, key="remember"):
                        # 更新复习记录
                        word_info = user_data["learned_words"][current_word_text]
                        word_info["review_count"] = word_info.get("review_count", 0) + 1
                        word_info["correct_count"] = word_info.get("correct_count", 0) + 1
                        word_info["next_review"] = get_next_review_date(word_info["review_count"])
                        save_user_data(user_data)
                        
                        st.session_state.review_index += 1
                        st.rerun()
                
                with col2:
                    if st.button("❌ 忘记了", use_container_width=True, key="forget"):
                        # 重置复习计数
                        word_info = user_data["learned_words"][current_word_text]
                        word_info["review_count"] = 0
                        word_info["next_review"] = get_next_review_date(0)
                        
                        # 添加到难词本
                        if current_word_text not in user_data["difficult_words"]:
                            user_data["difficult_words"].append(current_word_text)
                        
                        save_user_data(user_data)
                        st.session_state.review_index += 1
                        st.rerun()
                
                # 进度条
                progress = st.session_state.review_index / len(review_words)
                st.progress(progress)
                st.write(f"进度：{st.session_state.review_index} / {len(review_words)}")
        
        else:
            # 复习完成
            st.markdown("""
            <div class='success-box'>
                <h2>🎉 复习完成！</h2>
                <p>今天的复习任务已全部完成，明天继续加油！</p>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button("重新开始"):
                st.session_state.review_index = 0
                st.rerun()
    
    # 难词本
    st.markdown("---")
    st.markdown("### 📕 难词本")
    
    if user_data["difficult_words"]:
        st.write(f"共 {len(user_data['difficult_words'])} 个难词")
        
        for word_text in user_data["difficult_words"][:20]:  # 显示前20个
            word_info = user_data["learned_words"].get(word_text, {}).get("word_info", {})
            if word_info:
                col1, col2, col3 = st.columns([2, 3, 1])
                with col1:
                    st.write(f"**{word_text}**")
                with col2:
                    st.write(f"{word_info.get('meaning', '')}")
                with col3:
                    if st.button("移除", key=f"remove_{word_text}"):
                        user_data["difficult_words"].remove(word_text)
                        save_user_data(user_data)
                        st.rerun()
    else:
        st.info("难词本为空，继续努力！")

# ==================== 词汇测试 ====================
elif page == "📝 词汇测试":
    st.markdown("<h1 class='main-header'>📝 词汇量测试</h1>", unsafe_allow_html=True)
    
    st.markdown("""
    <div class='info-box'>
        <p>词汇量测试将随机抽取单词进行测试，帮助你了解自己的词汇水平。</p>
    </div>
    """, unsafe_allow_html=True)
    
    # 测试设置
    col1, col2 = st.columns(2)
    
    with col1:
        test_count = st.slider("测试单词数量", 10, 50, 20)
    
    with col2:
        test_type = st.selectbox("测试类型", ["英译中", "中译英", "混合模式"])
    
    if st.button("🎯 开始测试", type="primary"):
        # 准备测试题目
        test_words = random.sample(vocabulary, min(test_count, len(vocabulary)))
        st.session_state.test_questions = test_words
        st.session_state.test_index = 0
        st.session_state.test_score = 0
        st.session_state.test_type = test_type
        st.session_state.quiz_mode = "vocab_test"
        st.rerun()
    
    # 进行测试
    if st.session_state.quiz_mode == "vocab_test" and st.session_state.test_questions:
        questions = st.session_state.test_questions
        idx = st.session_state.test_index
        test_type = st.session_state.get("test_type", "英译中")
        
        if idx < len(questions):
            current = questions[idx]
            
            st.markdown(f"**第 {idx + 1} / {len(questions)} 题**")
            
            # 根据测试类型显示题目
            if test_type == "英译中":
                st.markdown(f"### {current['word']}")
                st.markdown(f"*{current['phonetic']}*")
                
                # 生成选项
                options = [current['meaning']]
                other_words = [w for w in vocabulary if w['word'] != current['word']]
                for w in random.sample(other_words, min(3, len(other_words))):
                    options.append(w['meaning'])
                random.shuffle(options)
                
                answer = st.radio("选择正确的中文意思：", options, key=f"vocab_q_{idx}")
                correct = current['meaning']
            
            elif test_type == "中译英":
                st.markdown(f"### {current['meaning']}")
                
                # 生成选项
                options = [current['word']]
                other_words = [w for w in vocabulary if w['word'] != current['word']]
                for w in random.sample(other_words, min(3, len(other_words))):
                    options.append(w['word'])
                random.shuffle(options)
                
                answer = st.radio("选择正确的英文单词：", options, key=f"vocab_q_{idx}")
                correct = current['word']
            
            else:  # 混合模式
                if random.random() > 0.5:
                    st.markdown(f"### {current['word']}")
                    st.markdown(f"*{current['phonetic']}*")
                    options = [current['meaning']]
                    other_words = [w for w in vocabulary if w['word'] != current['word']]
                    for w in random.sample(other_words, min(3, len(other_words))):
                        options.append(w['meaning'])
                    random.shuffle(options)
                    answer = st.radio("选择正确的中文意思：", options, key=f"vocab_q_{idx}")
                    correct = current['meaning']
                else:
                    st.markdown(f"### {current['meaning']}")
                    options = [current['word']]
                    other_words = [w for w in vocabulary if w['word'] != current['word']]
                    for w in random.sample(other_words, min(3, len(other_words))):
                        options.append(w['word'])
                    random.shuffle(options)
                    answer = st.radio("选择正确的英文单词：", options, key=f"vocab_q_{idx}")
                    correct = current['word']
            
            if st.button("确认答案", key=f"vocab_confirm_{idx}"):
                if answer == correct:
                    st.success("✅ 正确！")
                    st.session_state.test_score += 1
                else:
                    st.error(f"❌ 错误！正确答案是：{correct}")
                
                st.session_state.test_index += 1
                st.rerun()
            
            # 进度条
            progress = idx / len(questions)
            st.progress(progress)
        
        else:
            # 测试结束
            score = st.session_state.test_score
            total = len(questions)
            percentage = int(score / total * 100)
            
            # 估算词汇量
            estimated_vocab = int(len(vocabulary) * (score / total))
            
            st.markdown(f"""
            <div class='success-box'>
                <h2>🎉 测试完成！</h2>
                <p>得分：{score} / {total} ({percentage}%)</p>
                <p>预估词汇量：约 {estimated_vocab} 个单词</p>
            </div>
            """, unsafe_allow_html=True)
            
            # 保存测试记录
            test_record = {
                "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "score": score,
                "total": total,
                "percentage": percentage,
                "estimated_vocab": estimated_vocab
            }
            user_data["test_history"].append(test_record)
            save_user_data(user_data)
            
            if st.button("再来一次"):
                st.session_state.quiz_mode = None
                st.rerun()

# ==================== 学习统计 ====================
elif page == "📊 学习统计":
    st.markdown("<h1 class='main-header'>📊 学习统计</h1>", unsafe_allow_html=True)
    
    # 总体统计
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("单词总数", len(vocabulary))
    with col2:
        st.metric("已学单词", len(user_data["learned_words"]))
    with col3:
        st.metric("难词数量", len(user_data["difficult_words"]))
    with col4:
        st.metric("测试次数", len(user_data["test_history"]))
    
    st.markdown("---")
    
    # 学习进度
    st.markdown("### 📈 学习进度")
    
    if user_data["learned_words"]:
        # 按年级统计
        grade_stats = {}
        for word, info in user_data["learned_words"].items():
            grade = info.get("word_info", {}).get("grade", 0)
            if grade not in grade_stats:
                grade_stats[grade] = 0
            grade_stats[grade] += 1
        
        grade_names = {1: "一年级", 2: "二年级", 3: "三年级", 4: "四年级", 
                       5: "五年级", 6: "六年级", 7: "七年级", 8: "八年级", 9: "九年级"}
        
        for grade, count in sorted(grade_stats.items()):
            total_in_grade = len([w for w in vocabulary if w["grade"] == grade])
            if total_in_grade > 0:
                percentage = int(count / total_in_grade * 100)
                st.write(f"**{grade_names.get(grade, f'{grade}年级')}**: {count}/{total_in_grade} ({percentage}%)")
                st.progress(percentage / 100)
    else:
        st.info("还没有学习记录，快去背单词吧！")
    
    st.markdown("---")
    
    # 测试历史
    st.markdown("### 📝 测试历史")
    
    if user_data["test_history"]:
        for record in reversed(user_data["test_history"][-10:]):  # 显示最近10次
            col1, col2, col3 = st.columns(3)
            with col1:
                st.write(f"📅 {record['date']}")
            with col2:
                st.write(f"得分：{record['score']}/{record['total']} ({record['percentage']}%)")
            with col3:
                st.write(f"预估词汇量：{record['estimated_vocab']}")
    else:
        st.info("还没有测试记录，快去测试吧！")
    
    st.markdown("---")
    
    # 数据管理
    st.markdown("### ⚙️ 数据管理")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📥 导出学习数据"):
            import io
            data_str = json.dumps(user_data, ensure_ascii=False, indent=2)
            st.download_button(
                label="下载 JSON 文件",
                data=data_str,
                file_name=f"english_learning_data_{datetime.now().strftime('%Y%m%d')}.json",
                mime="application/json"
            )
    
    with col2:
        if st.button("🗑️ 重置学习数据"):
            if st.checkbox("确认重置（此操作不可恢复）"):
                user_data = {
                    "learned_words": {},
                    "difficult_words": [],
                    "test_history": [],
                    "total_study_days": 0,
                    "last_study_date": None,
                    "chat_history": []
                }
                save_user_data(user_data)
                st.success("数据已重置！")
                st.rerun()

# ==================== 聊天助手 ====================
elif page == "💬 聊天助手":
    st.markdown("<h1 class='main-header'>💬 聊天助手</h1>", unsafe_allow_html=True)
    
    st.markdown("""
    <div class='info-box'>
        <p>👋 你好！我是你的英语学习小助手。你可以问我：</p>
        <ul>
            <li>单词的意思和用法</li>
            <li>英语学习建议</li>
            <li>语法问题</li>
            <li>或者随便聊聊！</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
    
    # 聊天历史
    chat_container = st.container()
    
    with chat_container:
        if user_data["chat_history"]:
            for msg in user_data["chat_history"][-20:]:  # 显示最近20条
                if msg["role"] == "user":
                    st.markdown(f"**🧑 你**: {msg['content']}")
                else:
                    st.markdown(f"**🤖 助手**: {msg['content']}")
                st.markdown("---")
    
    # 输入框
    user_input = st.text_input("输入你的问题：", key="chat_input_field")
    
    col1, col2 = st.columns([1, 4])
    
    with col1:
        if st.button("发送", type="primary"):
            if user_input:
                # 添加用户消息
                user_data["chat_history"].append({
                    "role": "user",
                    "content": user_input,
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M")
                })
                
                # 生成回复
                response = generate_chat_response(user_input, vocabulary, user_data)
                
                user_data["chat_history"].append({
                    "role": "assistant",
                    "content": response,
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M")
                })
                
                save_user_data(user_data)
                st.rerun()
    
    with col2:
        if st.button("清空聊天记录"):
            user_data["chat_history"] = []
            save_user_data(user_data)
            st.rerun()

def generate_chat_response(user_input, vocabulary, user_data):
    """生成聊天回复"""
    user_input_lower = user_input.lower()
    
    # 查询单词
    for word in vocabulary:
        if word["word"].lower() == user_input_lower:
            return f"📖 **{word['word']}** {word['phonetic']}\n\n词性：{word['pos']}\n意思：{word['meaning']}\n\n年级：{word['grade']}年级\n分类：{word['category']}"
    
    # 学习建议
    if "怎么学" in user_input or "学习方法" in user_input:
        return """📚 **英语学习建议**：

1. **每天坚持**：每天学习15-30分钟，比一周学一次效果好得多
2. **多听多说**：听英语歌曲、看英语视频，培养语感
3. **记单词技巧**：
   - 联想记忆法
   - 词根词缀法
   - 在句子中记忆
4. **及时复习**：利用艾宾浩斯遗忘曲线，定期复习
5. **勇于开口**：不要怕犯错，多说多练

加油！你一定可以的！💪"""
    
    # 词汇量相关
    if "词汇量" in user_input or "多少词" in user_input:
        learned = len(user_data["learned_words"])
        total = len(vocabulary)
        return f"📊 **你的词汇量统计**：\n\n已学单词：{learned} 个\n单词总数：{total} 个\n掌握率：{int(learned/total*100) if total > 0 else 0}%\n\n继续努力，争取掌握更多单词！💪"
    
    # 复习相关
    if "复习" in user_input:
        review_words = get_words_for_review(user_data)
        return f"🔄 **复习提醒**：\n\n今天有 {len(review_words)} 个单词需要复习。\n\n点击左侧「复习单词」开始复习吧！"
    
    # 鼓励
    if "累" in user_input or "难" in user_input or "放弃" in user_input:
        return "💪 学习确实需要坚持，但你已经做得很好了！\n\n休息一下，调整心态，然后继续前进。每一个小进步都是成功！\n\n🌟 Remember: Every expert was once a beginner!"
    
    # 问候
    if "你好" in user_input or "hi" in user_input_lower or "hello" in user_input_lower:
        return "👋 你好！我是你的英语学习小助手！\n\n有什么我可以帮助你的吗？你可以问我单词的意思、学习方法，或者随便聊聊！"
    
    # 默认回复
    return f"🤔 我理解你说的是「{user_input}」。\n\n作为英语学习助手，我可以帮你：\n- 查询单词意思（直接输入单词即可）\n- 提供学习建议\n- 查看学习进度\n\n有什么具体问题吗？"

# 页脚
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 1rem;">
    <p>📚 英语学习小助手 | 上海五四学制 | Made with ❤️</p>
    <p>数据自动保存在云端，刷新页面不会丢失</p>
</div>
""", unsafe_allow_html=True)
