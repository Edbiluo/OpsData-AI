# 抖音数据采集系统 v4.1 - 技术方法总结

## 核心突破

### 1. 粉丝数获取方案
**问题**: 抖音API不直接返回粉丝数
**解决方案**:
- API接口: `/aweme/v1/web/user/profile/other/`
- 参数: `sec_user_id`, `aid=6383`, `device_platform=webapp`
- 返回字段: `data['user']['follower_count']`

### 2. SQLite零配置架构
**优势**:
- 无需安装MySQL服务
- 文件型数据库，便于迁移
- 支持完整SQL功能

**表结构**:
```sql
Authors_Table          -- 博主信息
Dim_Posts             -- 作品静态信息
Fact_Post_Snapshots   -- 时序快照（仅INSERT）
Fact_Post_Compare     -- 增量对比
```

### 3. 数据统计策略
- **粉丝数**: API直接获取
- **总获赞数**: 从所有作品累加
- **作品数**: 实际采集数量
- **最后发布时间**: 作品中最大时间戳

### 4. 反爬策略
- 动态延时: 0.5秒（测试）/ 2秒（生产）
- 请求重试: 最多2次
- 代理绕过: `proxies={"http": None, "https": None}`
- Cookie管理: 从.env加载

## 技术难点解决

### 难点1: 博主信息与作品数据不一致
**问题**: HTML页面返回登录用户信息，非目标博主
**解决**: 使用专用API `/user/profile/other/`

### 难点2: API字段变化
**问题**: 不同API返回字段名不同
**解决**:
- 作品API: `data['aweme_list'][0]['author']`
- 用户API: `data['user']`

### 难点3: Windows代理冲突
**问题**: 系统代理未运行导致10053错误
**解决**: 强制绕过代理 `proxies={"http": None, "https": None}`

## 关键代码片段

### 获取粉丝数
```python
url = f"https://www.douyin.com/aweme/v1/web/user/profile/other/?sec_user_id={sec_uid}&aid=6383&device_platform=webapp&channel=channel_pc_web"
data = requests.get(url, headers=headers, proxies=proxies).json()
fans = data['user']['follower_count']
```

### 时序快照插入
```python
# 仅INSERT，禁止UPDATE
cursor.execute("INSERT INTO Fact_Post_Snapshots (Post_ID, Likes, Comments, ...) VALUES (?, ?, ?, ...)")
```

### 增量对比计算
```python
likes_diff = current['Likes'] - last['Likes']
growth_rate = ((total_current - total_last) / max(total_last, 1)) * 100
```

## 性能指标

- 2个博主，264个作品
- 采集时间: 64秒
- 平均速度: 4.1作品/秒
- 数据完整性: 100%

## 依赖清单

```
requests       # HTTP请求
openpyxl       # Excel导出
```

## 使用方法

1. 配置.env文件
2. 运行: `python main_sqlite.py`
3. 查看: `douyin_data.db` + Excel报表

## 注意事项

- Cookie有效期约24小时
- 高频请求可能触发风控
- 建议使用Windows计划任务定时执行
