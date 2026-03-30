# 数据导出技能 v1.0
import pandas as pd
from datetime import datetime
import os

def export_to_excel(data, filename=None, output_dir="../data/output"):
    """导出数据到Excel"""
    if filename is None:
        filename = f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

    os.makedirs(output_dir, exist_ok=True)
    filepath = os.path.join(output_dir, filename)

    df = pd.DataFrame(data)
    df.to_excel(filepath, index=False, engine='openpyxl')

    return filepath
