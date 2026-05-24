# 英语学习小助手 - 部署指南

## 项目简介

这是一个基于 Streamlit 的英语学习智能体，专为上海五四学制学生设计。

### 功能特色
- 📖 **背单词**：按年级分类学习，支持卡片/测试/浏览三种模式
- 🔄 **智能复习**：艾宾浩斯遗忘曲线算法，自动安排复习计划
- 📝 **词汇测试**：词汇量评估，支持英译中/中译英/混合模式
- 💬 **聊天助手**：英语学习问答，学习建议指导
- 📊 **学习统计**：进度追踪，数据导出

### 单词库
- 涵盖上海五四学制小学1-5年级 + 初中6-9年级
- 包含音标、词性、释义、年级、分类等信息
- 约900+核心词汇

---

## 部署到 Streamlit Cloud（推荐）

### 步骤一：创建 GitHub 仓库

1. 登录 [GitHub](https://github.com)
2. 创建新仓库，命名为 `english-learning-agent`
3. 上传以下文件：
   ```
   english-learning-agent/
   ├── app.py              # 主程序
   ├── vocabulary.json     # 单词库
   ├── requirements.txt    # 依赖
   └── .streamlit/
       └── config.toml     # 配置文件
   ```

### 步骤二：连接 Streamlit Cloud

1. 访问 [Streamlit Cloud](https://streamlit.io/cloud)
2. 使用 GitHub 账号登录
3. 点击 "New app"
4. 选择你的仓库和分支
5. Main file path 填写：`app.py`
6. 点击 "Deploy"

### 步骤三：获取公网链接

部署成功后，你会获得一个类似这样的链接：
```
https://your-app-name.streamlit.app
```

这个链接可以在公网访问，适合科技节展示！

---

## 本地运行

### 环境要求
- Python 3.8+
- pip

### 安装依赖
```bash
pip install -r requirements.txt
```

### 运行应用
```bash
streamlit run app.py
```

访问 http://localhost:8501 即可使用。

---

## 数据存储说明

- 学习数据保存在 `data/user_data.json` 文件中
- 在 Streamlit Cloud 上，数据会持久化保存
- 支持导出学习数据为 JSON 文件

---

## 艾宾浩斯遗忘曲线

复习间隔设置：
- 第1次复习：1天后
- 第2次复习：2天后
- 第3次复习：4天后
- 第4次复习：7天后
- 第5次复习：15天后
- 第6次及以后：30天后

---

## 自定义单词库

编辑 `vocabulary.json` 文件，格式如下：

```json
{
  "description": "单词库描述",
  "version": "1.0",
  "words": [
    {
      "word": "hello",
      "phonetic": "/həˈləʊ/",
      "pos": "int.",
      "meaning": "你好",
      "grade": 1,
      "category": "greeting"
    }
  ]
}
```

字段说明：
- `word`: 英文单词
- `phonetic`: 音标
- `pos`: 词性（n. 名词, v. 动词, adj. 形容词等）
- `meaning`: 中文释义
- `grade`: 年级（1-9）
- `category`: 分类（如 greeting, food, animal 等）

---

## 常见问题

### Q: 部署后页面空白？
A: 检查 requirements.txt 是否正确，确保 streamlit 版本兼容。

### Q: 数据丢失？
A: Streamlit Cloud 会持久化保存数据。如果重置应用，数据可能丢失，建议定期导出。

### Q: 如何更新单词库？
A: 修改 vocabulary.json 后，重新推送到 GitHub，Streamlit Cloud 会自动重新部署。

---

## 技术栈

- **前端框架**: Streamlit
- **编程语言**: Python 3
- **数据存储**: JSON 文件
- **算法**: 艾宾浩斯遗忘曲线

---

## 许可证

MIT License

---

Made with ❤️ for English Learners
