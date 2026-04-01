-- 抖音数据采集数据库初始化脚本

CREATE DATABASE IF NOT EXISTS douyin_data DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE douyin_data;

-- 作者维度表
CREATE TABLE IF NOT EXISTS Dim_Author (
    author_id VARCHAR(64) PRIMARY KEY COMMENT '作者唯一ID',
    author_name VARCHAR(255) NOT NULL COMMENT '作者昵称',
    follower_count BIGINT DEFAULT 0 COMMENT '粉丝数',
    total_favorited BIGINT DEFAULT 0 COMMENT '总获赞数',
    aweme_count INT DEFAULT 0 COMMENT '作品数',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '首次采集时间',
    update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '最后更新时间',
    INDEX idx_update_time (update_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='作者维度表';

-- 作品维度表
CREATE TABLE IF NOT EXISTS Dim_Post (
    post_id VARCHAR(64) PRIMARY KEY COMMENT '作品ID',
    author_id VARCHAR(64) NOT NULL COMMENT '作者ID',
    title TEXT COMMENT '作品标题',
    video_url VARCHAR(512) COMMENT '视频链接',
    duration INT COMMENT '时长(秒)',
    publish_time BIGINT COMMENT '发布时间(Unix时间戳)',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '首次采集时间',
    INDEX idx_author_id (author_id),
    INDEX idx_publish_time (publish_time),
    FOREIGN KEY (author_id) REFERENCES Dim_Author(author_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='作品维度表';

-- 作品快照事实表
CREATE TABLE IF NOT EXISTS Fact_Post_Snapshot (
    snapshot_id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '快照ID',
    post_id VARCHAR(64) NOT NULL COMMENT '作品ID',
    snapshot_time DATETIME NOT NULL COMMENT '快照时间',
    digg_count BIGINT DEFAULT 0 COMMENT '点赞数',
    comment_count BIGINT DEFAULT 0 COMMENT '评论数',
    share_count BIGINT DEFAULT 0 COMMENT '分享数',
    collect_count BIGINT DEFAULT 0 COMMENT '收藏数',
    INDEX idx_post_time (post_id, snapshot_time),
    FOREIGN KEY (post_id) REFERENCES Dim_Post(post_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='作品快照事实表';

-- 作品对比事实表
CREATE TABLE IF NOT EXISTS Fact_Post_Compare (
    compare_id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '对比ID',
    post_id VARCHAR(64) NOT NULL COMMENT '作品ID',
    compare_time DATETIME NOT NULL COMMENT '对比时间',
    time_interval_hours DECIMAL(10,2) COMMENT '时间间隔(小时)',
    digg_delta BIGINT DEFAULT 0 COMMENT '点赞增量',
    comment_delta BIGINT DEFAULT 0 COMMENT '评论增量',
    share_delta BIGINT DEFAULT 0 COMMENT '分享增量',
    collect_delta BIGINT DEFAULT 0 COMMENT '收藏增量',
    digg_growth_rate DECIMAL(10,4) COMMENT '点赞增长率',
    comment_growth_rate DECIMAL(10,4) COMMENT '评论增长率',
    share_growth_rate DECIMAL(10,4) COMMENT '分享增长率',
    collect_growth_rate DECIMAL(10,4) COMMENT '收藏增长率',
    INDEX idx_post_time (post_id, compare_time),
    FOREIGN KEY (post_id) REFERENCES Dim_Post(post_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='作品对比事实表';
