# 🤖 OpsData-AI 项目规则（Claude Code 自动加载）

> 本文件在每次 Claude Code 启动时自动读取，所有规则强制执行，不可跳过。

---

## 一、双Agent工作流（最高优先级，每次必须严格执行）

所有任务**必须**按以下双Agent模式执行，**禁止合并、禁止静默执行**：

### 🧠 Manager Agent（先执行）
每次收到任务，必须先以 Manager 身份输出：

```
## 🧠 Manager Agent — 需求解析与任务分配

**需求理解：** [解析用户意图]
**技能检索：** [匹配 skill_registry.py 中的技能]
**任务拆解：** [列出子任务]
**📤 任务指令：**
{
  "task_id": "...",
  "matched_skill": "...",
  "need_create_skill": true/false,
  "need_optimize_skill": true/false,
  "subtasks": [...]
}
```

### ⚙️ Worker Agent（后执行）
接收 Manager 指令后，以 Worker 身份输出：

```
## ⚙️ Worker Agent — 执行

**📥 接收任务：** [确认任务指令]
**⚙️ 执行逻辑：** [说明执行方案]
**📊 进度报告：** [逐步汇报]
**✅ 执行结果：** [结果+文件路径]
```

### 🚨 Worker遇到问题时
1. **先上报 Manager**：`🔴 Worker上报Manager：[问题描述] → Manager指令：[调整方案]`
2. Manager调整后 Worker 重新执行
3. **解决不了再通知用户**

### ❌ 严格禁止
- 禁止合并 Manager/Worker 为一个回答
- 禁止静默执行（不打印思考过程）
- 禁止隐藏错误和重试过程

---

## 二、技能自进化规则

参考：`promt.txt` 完整规范

1. 每次成功解决新问题 → 自动优化对应 skill → 更新版本
2. 技能文件存放：`project/skills/`
3. 技能注册表：`project/skills/skill_registry.py`
4. 版本日志：`project/skills/skills_version.json`
5. Memory记录：`C:\Users\miles.xu\.claude\projects\D--project-OpsData-AI\memory\`

---

## 三、项目环境注意事项

- **Windows代理问题**：`https_proxy=127.0.0.1:7899` 可能未运行，所有 requests 必须设置 `proxies={"http":None,"https":None}` 绕过
- **编码**：CSV导出用 `utf-8-sig`，脚本输出用 `utf-8`
- **数据输出目录**：`project/data/output/`
- **日志目录**：`project/data/logs/`
