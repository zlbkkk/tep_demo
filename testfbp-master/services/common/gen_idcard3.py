# coding:utf-8
"""
code for id
"""
import os
from PIL import ImageFont, Image, ImageDraw

from utils.public import calculate_id_validity
from utils.idcard_entity import IDCard
import cv2
import random
import datetime
import numpy


create_time = datetime.datetime.now().strftime('%Y%m%d%H%M%S')


# 生成身份证
def paste_photo(img, img_back, zoom_size, center):
    img = cv2.resize(img, zoom_size)
    rows, cols, channels = img.shape
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    diff = [5, 30, 30]
    gb = hsv[0, 0]
    lower_blue = numpy.array(gb - diff)
    upper_blue = numpy.array(gb + diff)
    mask = cv2.inRange(hsv, lower_blue, upper_blue)
    for i in range(rows):
        for j in range(cols):
            if mask[i, j] == 0:
                img_back[center[0] + i, center[1] + j] = img[i, j]
    return img_back


def generator(idcard_info, name_font, other_font, bdate_font,
              id_font, idcard_empty_path, idcard_photo_path, save_dir,
              bk_path=None, input_name=None, input_idn=None,front_filename=None,back_filename=None):
    # 得到身份证信息
    if input_name is None:
        name = idcard_info.get_name()
    else:
        name = input_name
    if input_idn is None:
        idn = idcard_info.get_id()
    else:
        idn = input_idn
    gender = idcard_info.get_gender()
    nation = idcard_info.get_nation()
    year = str(idcard_info.get_birth_year())
    mon = str(idcard_info.get_birth_month())
    day = str(idcard_info.get_birth_day())
    org = idcard_info.get_province_name() + idcard_info.get_city_name() + '公安局'
    certificationExpire = calculate_id_validity(idn)
    valid_start = datetime.datetime.strptime(certificationExpire['start'], "%Y-%m-%d").strftime("%Y.%m.%d")
    if certificationExpire['end'] == "9999-12-31":
        valid_end = "长期"
    else:
        valid_end = datetime.datetime.strptime(certificationExpire['end'], "%Y-%m-%d").strftime("%Y.%m.%d")
    valid_range = valid_start + '-' + valid_end
    addr = idcard_info.get_addr()
    im = Image.open(idcard_empty_path)
    imarr = cv2.cvtColor(numpy.asarray(im), cv2.COLOR_RGB2BGR)

    # 在写字之前，换背景
    if bk_path is not None:
        # bk = cv2.imread(bk_path)
        bk = cv2.imdecode(numpy.fromfile(bk_path, dtype=numpy.uint8), cv2.IMREAD_COLOR)
        lower_blue = numpy.array([0, 0, 0])
        upper_blue = numpy.array([5, 5, 5])
        bg_mask_bin = cv2.inRange(imarr, lower_blue, upper_blue)

        bg_mask = cv2.cvtColor(bg_mask_bin, cv2.COLOR_GRAY2BGR)
        bk = cv2.resize(bk, (bg_mask.shape[1], bg_mask.shape[0]))
        bg_add = cv2.bitwise_and(bk, bg_mask)
        imarr = cv2.add(imarr, bg_add)

    im = Image.fromarray(cv2.cvtColor(imarr, cv2.COLOR_BGR2RGB))
    avatar = Image.open(idcard_photo_path)  # 500x670

    draw = ImageDraw.Draw(im)
    draw.text((630, 690), name, fill=(0, 0, 0), font=name_font)
    draw.text((630, 840), gender, fill=(0, 0, 0), font=other_font)
    draw.text((1030, 840), nation, fill=(0, 0, 0), font=other_font)
    draw.text((630, 980), year, fill=(0, 0, 0), font=bdate_font)
    draw.text((950, 980), mon, fill=(0, 0, 0), font=bdate_font)
    draw.text((1150, 980), day, fill=(0, 0, 0), font=bdate_font)
    start = 0
    loc = 1120
    while start + 11 < len(addr):
        draw.text((630, loc), addr[start:start + 11], fill=(0, 0, 0), font=other_font)
        start += 11
        loc += 100
    draw.text((630, loc), addr[start:], fill=(0, 0, 0), font=other_font)
    draw.text((870, 1475), idn, fill=(0, 0, 0), font=id_font)
    # 背面信息
    draw.text((1050, 2750), org, fill=(0, 0, 0), font=other_font)
    draw.text((1050, 2895), valid_range, fill=(0, 0, 0), font=other_font)
    avatar = cv2.cvtColor(numpy.asarray(avatar), cv2.COLOR_RGBA2BGRA)
    im = cv2.cvtColor(numpy.asarray(im), cv2.COLOR_RGBA2BGRA)
    im = paste_photo(avatar, im, (500, 670), (690, 1500))
    # 正反面图像分别保存
    gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    ret, binary = cv2.threshold(gray, 10, 128, cv2.THRESH_OTSU)
    # 从OpenCV 3.2开始，findContours不再修改源图像，而是将修改后的图像作为返回参数
    # 可以用help(cv2.findContours)来查看具体的返回值

    # 适应新旧两种版本的findContours输出
    contours_tuple = cv2.findContours(binary, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    if len(contours_tuple) == 2:  # 新版本
        contours = contours_tuple[0]
    else:  # 旧版本
        contours = contours_tuple[1]

    # 确保 contours 是一个列表，然后进行排序
    if not isinstance(contours, list):
        contours = list(contours)

    # 按轮廓的面积排序
    contours.sort(key=cv2.contourArea, reverse=True)

    # cv2.drawContours(im, [contours[0]], -1, (0, 255, 0), 3)
    # cv2.imwrite("xx.jpg", im)
    # 得到正反面的位置
    back = contours[0]  # 反面
    front = contours[1]  # 正面

    b_x, b_y, b_w, b_h = cv2.boundingRect(back)
    f_x, f_y, f_w, f_h = cv2.boundingRect(front)

    im_front = im[f_y:f_y + f_h, f_x:f_x + f_w]
    im_back = im[b_y:b_y + b_h, b_x:b_x + b_w]
    h = im_front.shape[0]
    w = im_front.shape[1]
    im_front = cv2.resize(im_front, (w, h))
    im_back = cv2.resize(im_back, (w, h))
    # cv2.imwrite(os.path.join(save_dir, f"idcard_full_{create_time}.jpg"), im)
    if front_filename is None:
        front_filename = os.path.join(save_dir, f"front_{name}_{create_time}.jpg")
    else:
        front_filename=os.path.join(save_dir, front_filename)
    if back_filename is None:
        back_filename = os.path.join(save_dir, f"back_{name}_{create_time}.jpg")
    else:
        back_filename = os.path.join(save_dir, back_filename)
    cv2.imencode('.jpg', im_back)[1].tofile(back_filename)
    cv2.imencode('.jpg', im_front)[1].tofile(front_filename)


# 生成随机的身份证号码函数
def generate_province_code():
    """随机生成省份代码"""
    return random.randint(11, 65)


def generate_city_county_code():
    """随机生成城市和区县代码"""
    city_code = random.randint(1, 99)
    county_code = random.randint(1, 99)
    return f"{city_code:02d}{county_code:02d}"


def generate_birthday(start_year=1960, end_year=2000):
    """随机生成出生日期"""
    start_date = datetime.date(start_year, 1, 1)
    end_date = datetime.date(end_year, 12, 31)
    time_between_dates = end_date - start_date
    days_between_dates = time_between_dates.days
    random_number_of_days = random.randrange(days_between_dates)
    random_date = start_date + datetime.timedelta(days=random_number_of_days)
    return random_date.strftime("%Y%m%d")


def generate_sequence_code(gender='M'):
    """生成顺序码，结合性别，男性奇数，女性偶数"""
    sequence = random.randint(0, 499) * 2
    if gender.upper() == 'M':
        return f"{sequence + 1:03d}"
    else:
        return f"{sequence:03d}"


def calculate_checksum(id_number):
    """计算校验码"""
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_code_map = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']
    total = sum(int(num) * weight for num, weight in zip(id_number, weights))
    mod = total % 11
    return check_code_map[mod]


def generate_id_card(gender='M'):
    province_code = generate_province_code()
    city_county_code = generate_city_county_code()
    birthday_code = generate_birthday()
    sequence_code = generate_sequence_code(gender)

    id_number_17 = f"{province_code:02d}{city_county_code}{birthday_code}{sequence_code}"
    checksum = calculate_checksum(id_number_17)

    return id_number_17 + checksum


# 常见中文姓氏
surnames = [
    "艾", "安", "白", "包", "卞", "边", "毕", "蔡", "曹", "岑", "常", "车",
    "陈", "程", "池", "邓", "丁", "董", "杜", "段", "樊", "范", "方", "费",
    "冯", "符", "傅", "甘", "高", "戈", "古", "谷", "关", "管", "郭", "韩",
    "杭", "郝", "何", "贺", "洪", "侯", "胡", "华", "黄", "贾", "蒋", "金",
    "康", "柯", "孔", "赖", "蓝", "郎", "乐", "雷", "黎", "李", "连", "廖",
    "林", "凌", "刘", "龙", "卢", "陆", "鲁", "罗", "骆", "吕", "马", "孟",
    "米", "苗", "缪", "莫", "穆", "倪", "宁", "欧", "潘", "彭", "钱", "乔",
    "秦", "裘", "屈", "饶", "任", "邵", "沈", "施", "石", "时", "史", "司空",
    "司", "宋", "苏", "孙", "谭", "汤", "唐", "陶", "田", "童", "万", "汪",
    "王", "韦", "魏", "温", "文", "吴", "武", "席", "夏", "萧", "谢", "邢",
    "熊", "徐", "许", "薛", "严", "颜", "杨", "姚", "叶", "易", "殷", "应",
    "尤", "于", "余", "俞", "虞", "袁", "詹", "詹", "张", "章", "赵", "郑",
    "钟", "周", "朱", "褚", "庄", "卓", "欧阳", "上官", "司马", "东方", "第五"
                                                          "公孙", "独孤", "南宫", "诸葛", "尉迟", "皇甫", "宇文", "慕容", "百里", "长孙",
    "轩辕"
]

# 常见中文名字
names = [
    "伟", "芳", "娜", "秀英", "敏", "静", "丽", "强", "磊", "军", "志军",
    "洋", "勇", "艳", "杰", "娟", "涛", "明", "超", "霞", "平", "志平",
    "刚", "桂英", "佳", "慧", "荣", "红", "宁", "安", "一", "健", "小健",
    "春", "梅", "华", "东", "洪", "松", "宇", "博", "嘉", "轩", "轩轩",
    "毅", "然", "波", "凯", "晨", "鹏", "昊", "楠", "钧", "晗", "晗晗",
    "欣", "欣怡", "俊", "淼", "涵", "彬", "旭", "轩", "慧", "琳", "琳琳",
    "欣欣", "怡怡", "俊俊", "淼淼", "涵涵", "彬彬", "旭旭", "轩轩", "慧慧",
    "玉兰", "志强", "小丽", "建华", "晓明", "小刚", "雪", "晶", "俊杰", "凯旋"
]


def generate_name():
    surname = random.choice(surnames)
    given_name = random.choice(names)
    full_name = surname + given_name
    return full_name


if __name__ == "__main__":
    original_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
    name_font = ImageFont.truetype(f'{original_dir}/resource/font/simsun.ttf', 72)
    other_font = ImageFont.truetype(f'{original_dir}/resource/font/hei.ttf', 60)
    bdate_font = ImageFont.truetype(f'{original_dir}/resource/font/fzhei.ttf', 60)
    id_font = ImageFont.truetype(f'{original_dir}/resource/font/ocrb10bt.ttf', 72)

    random_sex = random.randint(0, 1)  # 随机生成男(1)或女(0)

    if random_sex == "1":
        id = generate_id_card("M")
    else:
        id = generate_id_card("F")
    print(id)

    # id="203745196802014702"
    provinceName = "广东省"
    cityName = "深圳市"
    addr = "广东省深圳市南山区南头街道常兴路111号"
    # 随机生成姓名
    name = generate_name()
    # 固定生成姓名
    # name = "袁刚晨"
    print(name)
    nation = "汉族"
    idcard = IDCard(name, nation, addr, id, provinceName, cityName)
    idcard_empty_path = "../../resource/bkimg/idcard_empty.png"
    idcard_photo_path = "../../resource/bkimg/idcard_avatar.png"
    bk_path = "../../resource/bkimg/black.jpg"
    idcard_save_dir = "../../files/"
    generator(idcard, name_font, other_font, bdate_font, id_font, idcard_empty_path,
              idcard_photo_path, idcard_save_dir, bk_path)
