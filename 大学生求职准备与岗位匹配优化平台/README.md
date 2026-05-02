# 大学生求职准备与岗位匹配优化平台

一个基于多Agent协作的智能求职准备平台，帮助大学生将个人经历转化为企业认可的能力表述。

## 核心功能

- **岗位智能分析**：深度解析岗位JD，提取核心能力要求
- **简历智能优化**：基于岗位要求优化简历表达
- **能力精准匹配**：识别能力差距，提供提升建议
- **面试题库生成**：基于简历和岗位生成个性化面试题
- **准备计划制定**：制定个性化学习计划

## 系统架构

本系统采用多Agent协作架构，由主控Agent统一调度以下子Agent：

- 岗位解析Agent（Job Analysis Agent）
- 经历抽取Agent（Experience Extraction Agent）
- 能力映射Agent（Capability Mapping Agent）
- 简历优化Agent（Resume Optimization Agent）
- 模拟问答Agent（Mock Interview Agent）
- 准备规划Agent（Preparation Planning Agent）

## 技术栈

### 后端
- **框架**：FastAPI
- **Agent框架**：LangGraph
- **数据库**：SQLAlchemy + SQLite（开发）/ PostgreSQL（生产）
- **向量数据库**：Qdrant（可选）
- **缓存**：Redis（可选）

### AI模型
- GPT-4 / Claude 3.5 / GLM-4（通过API调用）

## 项目结构

```
backend/
├── agents/
│   ├── main_controller/      # 主控Agent
│   ├── job_analysis/         # 岗位解析Agent
│   ├── experience_extraction/ # 经历抽取Agent
│   ├── capability_mapping/   # 能力映射Agent
│   ├── resume_optimization/  # 简历优化Agent
│   ├── mock_interview/       # 模拟问答Agent
│   └── preparation_planning/ # 准备规划Agent
├── core/                     # 核心配置
├── main.py                   # 应用入口
└── requirements.txt          # 依赖包
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

创建 `.env` 文件：

```env
OPENAI_API_KEY=your-api-key
OPENAI_MODEL=gpt-4
DEBUG=True
```

### 3. 启动服务

```bash
cd backend
python main.py
```

服务将在 `http://localhost:8000` 启动。

### 4. 访问API文档

打开浏览器访问：`http://localhost:8000/docs`

## API接口

### 岗位分析
```bash
POST /api/v1/job-analysis
{
  "jd_text": "岗位JD内容",
  "company_info": "公司信息（可选）"
}
```

### 简历解析
```bash
POST /api/v1/resume-extraction
{
  "resume_text": "简历内容",
  "education_info": "教育背景（可选）"
}
```

### 能力匹配
```bash
POST /api/v1/capability-mapping
{
  "job_analysis_result": {},
  "resume_extraction_result": {}
}
```

### 简历优化
```bash
POST /api/v1/resume-optimization
{
  "resume_text": "简历内容",
  "target_position": {},
  "capability_mapping": {}
}
```

### 面试准备
```bash
POST /api/v1/mock-interview
{
  "target_position": {},
  "resume_extraction": {},
  "difficulty_preference": "medium"
}
```

### 完整工作流
```bash
POST /api/v1/full-workflow
{
  "jd_text": "岗位JD",
  "resume_text": "简历内容",
  "company_info": "公司信息（可选）"
}
```

## 核心流程

### 1. 岗位匹配流程
```
用户输入岗位JD → 岗位解析Agent → 经历抽取Agent → 能力映射Agent → 匹配报告
```

### 2. 简历优化流程
```
用户上传简历 → 简历优化Agent → 多版本简历生成
```

### 3. 面试准备流程
```
简历 + 岗位 → 题库生成 → 计划制定
```

## 配置说明

### Agent配置
在 `backend/core/config.py` 中配置：

- `openai_api_key`: OpenAI API密钥
- `openai_model`: 使用的模型
- `qdrant_host/port`: 向量数据库配置
- `database_url`: 数据库连接

### 性能优化
- 使用Redis缓存常见结果
- 使用向量数据库加速检索
- 实现分级模型使用策略

## 开发指南

### 添加新的Agent
1. 在 `backend/agents/` 下创建新目录
2. 实现 `schemas.py`（数据模型）
3. 实现 `agent.py`（业务逻辑）
4. 在 `main.py` 中注册Agent

### 测试
```bash
pytest tests/
```

## 部署

### Docker部署
```bash
docker build -t job-platform .
docker run -p 8000:8000 job-platform
```

### 生产环境
建议使用：
- Gunicorn + Uvicorn workers
- PostgreSQL数据库
- Redis缓存
- 向量数据库（Milvus/Qdrant）

## 成本估算

日均Token消耗：6000万+
月度基础设施成本：¥5000-7000

成本优化策略：
- 分级模型使用
- 结果缓存
- Prompt优化

## 许可证

MIT License

## 联系方式

如有问题，请提交Issue。

---

*版本：1.0.0*
*最后更新：2026年5月*
