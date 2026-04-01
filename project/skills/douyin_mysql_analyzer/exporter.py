"""Excel报表导出模块"""
from openpyxl import Workbook
from datetime import datetime
from typing import List, Dict
import os

class ExcelExporter:
    def __init__(self, output_dir: str):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def export_compare_report(self, compare_data: List[Dict], authors_data: List[Dict]):
        """导出对比报表"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{self.output_dir}/douyin_report_{timestamp}.xlsx"

        wb = Workbook()

        # 作品增量数据
        ws1 = wb.active
        ws1.title = '作品增量数据'
        if compare_data:
            headers = list(compare_data[0].keys())
            ws1.append(headers)
            for row in compare_data:
                ws1.append([row.get(h) for h in headers])

        # 作者数据
        ws2 = wb.create_sheet('作者数据')
        if authors_data:
            headers = list(authors_data[0].keys())
            ws2.append(headers)
            for row in authors_data:
                ws2.append([row.get(h) for h in headers])

        wb.save(filename)
        return filename
