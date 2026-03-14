# -*- coding: utf-8 -*-
"""
@Time  ： 2025/3/12 11:24
@Auth  ： huangliyu
@Email :huangliyu@linklogis.com
@Team  : 产融开发团队
@project ：Fbp
"""
from PIL import Image, ImageDraw, ImageFont
import datetime

# 1. 创建空白画布（A4纸大小：2480x3508像素，RGB模式，白色背景）
width, height = 2480, 3508
image = Image.new("RGB", (width, height), "white")
draw = ImageDraw.Draw(image)

# 2. 加载中文字体（确保系统有中文字体文件，或指定本地字体路径）
font_path = "simsun.ttc"  # 宋体字体，需替换为实际路径
font_title = ImageFont.truetype(font_path, 80)
font_text = ImageFont.truetype(font_path, 50)

# 3. 绘制发票标题
title = "增值税普通发票"
title_width, title_height = draw.textsize(title, font=font_title)
draw.text(((width - title_width) // 2, 100), title, fill="black", font=font_title)

# 4. 绘制发票基本信息
invoice_number = f"发票编号：INV-2023-001"
invoice_date = f"开票日期：{datetime.date.today().strftime('%Y-%m-%d')}"
seller_info = "卖方：XXX科技有限公司"
buyer_info = "买方：YYY有限公司"

draw.text((200, 300), invoice_number, fill="black", font=font_text)
draw.text((200, 400), invoice_date, fill="black", font=font_text)
draw.text((200, 500), seller_info, fill="black", font=font_text)
draw.text((200, 600), buyer_info, fill="black", font=font_text)

# 5. 绘制商品明细表格
headers = ["商品名称", "数量", "单价（元）", "金额（元）"]
rows = [
    ["笔记本电脑", "1", "8999.00", "8999.00"],
    ["鼠标", "2", "199.00", "398.00"],
    ["总计", "", "", "9397.00"]
]

# 表格起始坐标和参数
table_x, table_y = 200, 800
col_widths = [600, 200, 300, 300]  # 各列宽度
row_height = 100

# 绘制表头
for i, header in enumerate(headers):
    x = table_x + sum(col_widths[:i])
    draw.rectangle([x, table_y, x + col_widths[i], table_y + row_height], outline="black")
    draw.text((x + 20, table_y + 20), header, fill="black", font=font_text)

# 绘制表格内容
for row_idx, row in enumerate(rows):
    y = table_y + (row_idx + 1) * row_height
    for col_idx, cell in enumerate(row):
        x = table_x + sum(col_widths[:col_idx])
        draw.rectangle([x, y, x + col_widths[col_idx], y + row_height], outline="black")
        draw.text((x + 20, y + 20), cell, fill="black", font=font_text)

# 6. 保存图片
image.save("invoice.png")
print("发票图片已生成：invoice.png")