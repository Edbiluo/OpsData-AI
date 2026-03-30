# 数据清洗技能 v1.0
import pandas as pd

def clean_data(data):
    """数据清洗和格式化"""
    df = pd.DataFrame(data)

    # 去重
    df = df.drop_duplicates()

    # 去除空值
    df = df.dropna()

    # 去除首尾空格
    for col in df.select_dtypes(include=['object']).columns:
        df[col] = df[col].str.strip()

    return df.to_dict('records')
