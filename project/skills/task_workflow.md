# 任务执行工作流 Skill v5.0 ⭐ 当前使用版本

## 核心原则：双Agent显性化工作流（永久生效）

**每次任务必须严格执行：**
1. Manager Agent先解析需求、匹配技能、拆解任务
2. Worker Agent后执行操作、汇报进度、上报问题
3. 禁止合并、禁止静默执行、完整打印协作过程

---

## 工作流程

### 1. Manager解析需求
- 理解用户意图
- 检索 `skill_registry.py` 匹配现有技能
- 判断是否需要创建/优化skill
- 输出任务指令（JSON格式）

### 2. Worker执行任务
- 确认接收任务
- 说明执行方案
- 逐步汇报进度
- 遇到问题上报Manager（不直接通知用户）

### 3. 技能自进化
成功解决新问题后：
- 优化对应skill代码
- 更新 `skill_registry.py` 版本
- 记录到 `skills_version.json`
- 保存经验到Memory

---

## 当前技能库状态

### 核心技能（v5.0）
- **douyin_mysql_analyzer v5.0**: 三级表架构+智能分级更新+每日快照
- **dual_agent_workflow v2.0**: Manager/Worker协作规则（永久生效）

### 历史版本
- v4.1: SQLite零配置
- v4.0: MySQL时序快照
- v3.0: 纯Python采集+CSV导出

---

## 示例：抖音数据采集任务

**Manager**: 匹配douyin_mysql_analyzer v5.0 → 拆解为[配置加载、数据采集、智能更新、验收]
**Worker**: 执行main_v5.py → 汇报[2博主、265作品、新增265] → 验收通过

