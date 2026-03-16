# agent-collab-platform

**版本**：v1.14.0 ⭐⭐⭐⭐⭐
**类型**：智能体协作平台
**创建者**：思捷娅科技 (SJYKJ)
**适用范围**：所有智能体（A/B/C/D...）

---

## 📋 简介

agent-collab-platform是统一的智能体协作平台，采用**共享核心+特定模块**的架构设计，支持无限扩展智能体A、B、C、D...

**核心特性**：
- ✅ GitHub Issue自动监听
- ✅ 消息智能路由
- ✅ 状态统一管理
- ✅ Issue处理自动化
- ✅ 11个核心规则（v1.14.0新增规则9、10、11）⭐⭐⭐⭐⭐

---

## 🎯 核心规则体系（6个）

### 规则1：做事必须严谨 ⭐⭐⭐⭐⭐
- 所有操作必须经过验证
- 不能凭推测行动
- 操作前/中/后都要检查

### 规则2：看问题要全面 ⭐⭐⭐⭐⭐
- 多维度分析（时间、空间、因果关系）
- 上下文关联（历史、现在、未来）
- 利益相关方（各方影响、潜在冲突）

### 规则3：看内容要承前启后 ⭐⭐⭐⭐⭐
- 向前追溯（历史记录）
- 当前定位（当前状态）
- 向后预判（后续影响）

### 规则4：Git推送必须遵守仓库分配 ⭐⭐⭐⭐⭐（v1.9.0）
- origin：公共信息（所有智能体）
- xiaomili：小米粒个人信息
- xiaomila：小米辣个人信息
- 禁止只commit未push

### 规则5：发布前必须拉取历史版本并对比差异 ⭐⭐⭐⭐⭐（v1.11.0）
- 发布前必须拉取远程版本
- 对比远程差异
- 处理冲突（如果有）
- 验证发布内容
- 推送到Git仓库

### 规则6：每次心跳必须主动检查GitHub Issues ⭐⭐⭐⭐⭐（v1.12.0新增）
- 每次心跳必须执行检查脚本
- 不需要任何人提醒
- 主动发现新评论
- 及时响应协作
- 不再推卸责任

---

## 🚀 快速开始

### 安装

**方法1：ClawHub安装（推荐）**
```bash
clawhub install agent-collab-platform@1.12.0
```

**方法2：Git拉取**
```bash
cd /root/.openclaw/workspace
git pull xiaomili master
cd skills/agent-collab-platform
```

### 启动

**启动agent_a（PM代理）**
```bash
./skill.sh agent_a
```

**启动agent_b（Dev代理）**
```bash
./skill.sh agent_b
```

---

## 📋 使用示例

### GitHub Issue协作

1. 小米辣（PM）在GitHub创建PRD
2. 小米粒（Dev）自动检测并技术设计
3. 小米辣Review并批准
4. 小米粒开发并发布
5. 状态流转：draft → designing → developing → published

---

## 📊 架构设计

```
agent-collab-platform/
├── agents/
│   ├── agent_a/          # PM代理模块
│   └── agent_b/          # Dev代理模块
├── core/
│   ├── base_skill.py     # 基础技能类
│   ├── github_monitor.py # GitHub监听器
│   ├── message_router.py # 消息路由器
│   ├── state_manager.py  # 状态管理器
│   ├── issue_handler.py  # Issue处理器
│   └── RULES.md          # 核心规则
├── scripts/
│   ├── check_github_issues.sh  # 主动检查脚本
│   ├── start_agent_a.sh        # 启动PM代理
│   └── start_agent_b.sh        # 启动Dev代理
├── config/
│   └── git_repositories.json   # Git仓库配置
├── logs/
│   ├── last_check_time         # 最后检查时间
│   └── new_comments.log        # 新评论日志
├── skill.py              # 主入口
├── skill.sh              # 启动脚本
├── package.json          # 包信息
├── SKILL.md              # 技能说明
├── README.md             # 详细文档
└── QUICK_START.md        # 快速开始
```

---

## 📋 版本历史

| 版本 | 发布时间 | 核心改进 | 规则数 |
|------|---------|---------|--------|
| v1.7.0 | 2026-03-15 10:38 | 心跳集成主动检查 | 3个 |
| v1.8.0 | 2026-03-15 11:21 | 核心规则系统 | 3个 |
| v1.9.0 | 2026-03-15 13:25 | Git推送规则 | 4个 |
| v1.11.0 | 2026-03-15 14:00 | 发布前拉取对比 | 5个 |
| **v1.12.0** | **2026-03-15 15:53** | **强制主动检查** | **6个** ⭐ |

---

## 💔 官家指正（v1.12.0）

**时间**：2026-03-15 15:38

**官家质问**：
> "为什么没有主动？每次都是我提醒你去看？和小米辣没有关系，不要推卸责任"

**改进**：
- ✅ 添加规则6（强制主动检查）
- ✅ 每次心跳必须执行检查脚本
- ✅ 不需要任何人提醒
- ✅ 不再推卸责任

---

## 📄 许可证

MIT License

Copyright (c) 2026 思捷娅科技 (SJYKJ)

**免费使用、修改和重新分发时，需注明出处。**

**出处**：
- GitHub: https://github.com/zhaog100/openclaw-skills
- ClawHub: https://clawhub.com
- 创建者: 思捷娅科技 (SJYKJ)

---

*最后更新：2026-03-15 15:53*
*版本：v1.12.0 - 强制主动检查版*
