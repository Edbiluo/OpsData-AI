-- ============================================
-- 抖音数据采集系统 - MySQL时序快照架构
-- 版本：4.0
-- 特性：仅INSERT，禁止UPDATE/DELETE
-- ============================================

-- 1. 作者基础信息表
CREATE TABLE IF NOT EXISTS Authors_Table (
    Author_ID VARCHAR(64) PRIMARY KEY COMMENT '作者唯一ID',
    Author_Name VARCHAR(255) NOT NULL COMMENT '作者名称',
    Fans_Count BIGINT DEFAULT 0 COMMENT '粉丝总数',
    Total_Likes BIGINT DEFAULT 0 COMMENT '获赞总数',
    Total_Posts INT DEFAULT 0 COMMENT '作品总数',
    Last_Post_Time BIGINT DEFAULT 0 COMMENT '最后发布作品时间(Unix时间戳)',
    Create_Time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '首次入库时间',
    Update_Time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '最后更新时间',
    INDEX idx_update_time (Update_Time),
    INDEX idx_last_post_time (Last_Post_Time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='作者基础信息表';

-- 2. 作品静态信息表（不变数据）
CREATE TABLE IF NOT EXISTS Dim_Posts (
    Post_ID VARCHAR(64) PRIMARY KEY COMMENT '作品唯一ID',
    Author_ID VARCHAR(64) NOT NULL COMMENT '作者ID',
    Publish_Time BIGINT NOT NULL COMMENT '发布时间(Unix时间戳)',
    Duration INT DEFAULT 0 COMMENT '作品时长(秒)',
    Post_Type ENUM('Video', 'Image') DEFAULT 'Video' COMMENT '作品类型',
    Title TEXT COMMENT '作品标题',
    URL VARCHAR(512) COMMENT '作品链接',
    Create_Time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '入库时间',
    INDEX idx_author_id (Author_ID),
    INDEX idx_publish_time (Publish_Time),
    FOREIGN KEY (Author_ID) REFERENCES Authors_Table(Author_ID) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='作品静态信息表';

-- 3. 作品动态时序快照表（每次抓取新增）
CREATE TABLE IF NOT EXISTS Fact_Post_Snapshots (
    Snapshot_ID BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '快照ID',
    Post_ID VARCHAR(64) NOT NULL COMMENT '作品ID',
    Capture_Time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '抓取时间',
    Likes BIGINT DEFAULT 0 COMMENT '点赞数',
    Comments BIGINT DEFAULT 0 COMMENT '评论数',
    Shares BIGINT DEFAULT 0 COMMENT '分享数',
    Collects BIGINT DEFAULT 0 COMMENT '收藏数',
    Views BIGINT DEFAULT 0 COMMENT '播放数',
    INDEX idx_post_capture (Post_ID, Capture_Time),
    INDEX idx_capture_time (Capture_Time),
    FOREIGN KEY (Post_ID) REFERENCES Dim_Posts(Post_ID) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='作品动态时序快照表';

-- 4. 数据增量对比表（快照差值）
CREATE TABLE IF NOT EXISTS Fact_Post_Compare (
    Compare_ID BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '对比ID',
    Post_ID VARCHAR(64) NOT NULL COMMENT '作品ID',
    Last_Snapshot_Time DATETIME NOT NULL COMMENT '上次快照时间',
    Current_Snapshot_Time DATETIME NOT NULL COMMENT '本次快照时间',
    Likes_Diff BIGINT DEFAULT 0 COMMENT '点赞增量',
    Comments_Diff BIGINT DEFAULT 0 COMMENT '评论增量',
    Shares_Diff BIGINT DEFAULT 0 COMMENT '分享增量',
    Collects_Diff BIGINT DEFAULT 0 COMMENT '收藏增量',
    Views_Diff BIGINT DEFAULT 0 COMMENT '播放增量',
    Growth_Rate DECIMAL(10,2) DEFAULT 0.00 COMMENT '综合增长率(%)',
    Create_Time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '计算时间',
    INDEX idx_post_compare (Post_ID, Current_Snapshot_Time),
    FOREIGN KEY (Post_ID) REFERENCES Dim_Posts(Post_ID) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='数据增量对比表';
