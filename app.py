import pymysql
import os
import json
import datetime
import base64
import random
from flask import Flask, render_template_string, request, g, jsonify

# ================= 配置与初始化 =================

app = Flask(__name__)
PORT = 5001

# MySQL 配置 (MAMP 默认配置)
MYSQL_CONFIG = {
    'host': '127.0.0.1',
    'port': 8889,        # MAMP 默认端口，如果改了请改为 3306
    'user': 'root',
    'password': 'root',  # MAMP 默认密码
    'db': 'waste_guide_db',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

# 23区列表
TOKYO_WARDS = [
    {'id': '千代田区', 'name': '千代田区 (Chiyoda)'},
    {'id': '中央区', 'name': '中央区 (Chuo)'},
    {'id': '港区', 'name': '港区 (Minato)'},
    {'id': '新宿区', 'name': '新宿区 (Shinjuku)'},
    {'id': '文京区', 'name': '文京区 (Bunkyo)'},
    {'id': '台東区', 'name': '台東区 (Taito)'},
    {'id': '墨田区', 'name': '墨田区 (Sumida)'},
    {'id': '江東区', 'name': '江東区 (Koto)'},
    {'id': '品川区', 'name': '品川区 (Shinagawa)'},
    {'id': '目黒区', 'name': '目黒区 (Meguro)'},
    {'id': '大田区', 'name': '大田区 (Ota)'},
    {'id': '世田谷区', 'name': '世田谷区 (Setagaya)'},
    {'id': '渋谷区', 'name': '渋谷区 (Shibuya)'},
    {'id': '中野区', 'name': '中野区 (Nakano)'},
    {'id': '杉並区', 'name': '杉並区 (Suginami)'},
    {'id': '豊島区', 'name': '豊島区 (Toshima)'},
    {'id': '北区', 'name': '北区 (Kita)'},
    {'id': '荒川区', 'name': '荒川区 (Arakawa)'},
    {'id': '板橋区', 'name': '板橋区 (Itabashi)'},
    {'id': '練馬区', 'name': '練馬区 (Nerima)'},
    {'id': '足立区', 'name': '足立区 (Adachi)'},
    {'id': '葛飾区', 'name': '葛飾区 (Katsushika)'},
    {'id': '江戸川区', 'name': '江戸川区 (Edogawa)'},
]

# 模拟区域规则
WARD_RULES_MOCK = {
    'default': {'burnable': [1, 4], 'resource': [2], 'non_burnable': [0]}, 
    '千代田区': {'burnable': [0, 3], 'resource': [5], 'non_burnable': [1]},
    '中央区': {'burnable': [1, 4], 'resource': [2], 'non_burnable': [0]},
    '港区':     {'burnable': [0, 3], 'resource': [4], 'non_burnable': [2]},
    '新宿区':   {'burnable': [1, 5], 'resource': [3], 'non_burnable': [0]},
    '文京区':   {'burnable': [2, 5], 'resource': [1], 'non_burnable': [4]},
    '台東区':   {'burnable': [0, 3], 'resource': [2], 'non_burnable': [5]},
    '墨田区':   {'burnable': [1, 4], 'resource': [3], 'non_burnable': [0]},
    '江東区':   {'burnable': [0, 3], 'resource': [2], 'non_burnable': [5]},
    '渋谷区':   {'burnable': [0, 3], 'resource': [5], 'non_burnable': [1]},
    '豊島区':   {'burnable': [1, 4], 'resource': [2], 'non_burnable': [5]},
}

# 多語言 UI
UI_TEXT = {
    'ja': {
        'title': '都内ごみ分別・収集日',
        'search_placeholder': 'ゴミの名前 (例: 電池)',
        'no_result_tip': '見つかりません。別の言葉で試してください。',
        'week_title': '今週の収集日',
        'ward_select_label': '地域を選択:',
        'cat_guide_title': '分別早見表',
        'camera_btn': '📱 カメラで認識',
        'camera_title': 'AI ごみ認識',
        'camera_tip': '写真を撮ってごみを自動認識',
        'notification_btn': '🔔 通知設定',
        'notification_title': 'リマインダー設定',
        'enable_notifications': '通知を有効にする',
        'reminder_time': 'リマインダー時間:',
        'save_settings': '設定を保存',
        'analyzing': '分析中...',
        'take_photo': '写真を撮る',
        'retake': '撮り直し',
        'days': ['日', '月', '火', '水', '木', '金', '土'],
        'types': {
            'burnable': '燃やすごみ',
            'non_burnable': '燃やさない',
            'resource': '資源ごみ',
            'oversized': '粗大ごみ',
            'hazardous': '有害・危険',
            'cloth': '古布・古紙',
            'plastic': 'プラ容器'
        }
    },
    'en': {
        'title': 'Tokyo Waste Guide',
        'search_placeholder': 'Search item (e.g. Battery)',
        'no_result_tip': 'No results found.',
        'week_title': 'Collection Schedule',
        'ward_select_label': 'Select Ward:',
        'cat_guide_title': 'Category Guide',
        'camera_btn': '📱 AI Recognition',
        'camera_title': 'AI Waste Recognition',
        'camera_tip': 'Take photo for auto recognition',
        'notification_btn': '🔔 Notifications',
        'notification_title': 'Reminder Settings',
        'enable_notifications': 'Enable Notifications',
        'reminder_time': 'Reminder Time:',
        'save_settings': 'Save Settings',
        'analyzing': 'Analyzing...',
        'take_photo': 'Take Photo',
        'retake': 'Retake',
        'days': ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'],
        'types': {
            'burnable': 'Burnable',
            'non_burnable': 'Non-burnable',
            'resource': 'Recyclable',
            'oversized': 'Oversized',
            'hazardous': 'Hazardous',
            'cloth': 'Cloth/Paper',
            'plastic': 'Plastic'
        }
    },
    'zh': {
        'title': '东京垃圾分类助手',
        'search_placeholder': '输入物品名 (如: 电池)',
        'no_result_tip': '无结果，请尝试其他关键词。',
        'week_title': '本周回收日程',
        'ward_select_label': '选择地区:',
        'cat_guide_title': '分类速查',
        'camera_btn': '📱 AI识别',
        'camera_title': 'AI垃圾识别',
        'camera_tip': '拍照自动识别垃圾分类',
        'notification_btn': '🔔 提醒设置',
        'notification_title': '提醒设置',
        'enable_notifications': '启用通知提醒',
        'reminder_time': '提醒时间:',
        'save_settings': '保存设置',
        'analyzing': '分析中...',
        'take_photo': '拍照',
        'retake': '重拍',
        'days': ['日', '一', '二', '三', '四', '五', '六'],
        'types': {
            'burnable': '可燃垃圾',
            'non_burnable': '不可燃垃圾',
            'resource': '资源垃圾',
            'oversized': '粗大垃圾',
            'hazardous': '有害垃圾',
            'cloth': '旧衣/旧纸',
            'plastic': '塑料容器'
        }
    }
}

# 数据库数据 - 大幅扩展的垃圾分类数据库
INITIAL_DATA = [
    # ===== 燃やすごみ（可燃垃圾）=====
    # 厨余类
    {'keyword': {'ja': '生ごみ', 'en': 'Kitchen Waste', 'zh': '厨余垃圾'}, 'search_term': 'namagomi burnable food kitchen', 'category_key': 'burnable', 'tips': {'ja': '水をよく切る', 'en': 'Drain water', 'zh': '沥干水分'}},
    {'keyword': {'ja': '調理済み食材', 'en': 'Cooked Food', 'zh': '剩饭剩菜'}, 'search_term': 'leftovers cooked food', 'category_key': 'burnable', 'tips': {'ja': '水分を切って', 'en': 'Remove moisture', 'zh': '去除水分'}},
    {'keyword': {'ja': '調料', 'en': 'Seasonings', 'zh': '调料'}, 'search_term': 'spice seasoning', 'category_key': 'burnable', 'tips': {'ja': '少量ずつ', 'en': 'Small amounts', 'zh': '少量投放'}},
    {'keyword': {'ja': '果物', 'en': 'Fruits', 'zh': '水果'}, 'search_term': 'fruit apple orange', 'category_key': 'burnable', 'tips': {'ja': '皮や種も含む', 'en': 'Include peels and seeds', 'zh': '包括果皮果核'}},
    {'keyword': {'ja': 'パン', 'en': 'Bread', 'zh': '面包'}, 'search_term': 'bread toast', 'category_key': 'burnable', 'tips': {'ja': 'そのまま', 'en': 'As is', 'zh': '直接投放'}},
    {'keyword': {'ja': '野菜くず', 'en': 'Vegetable Scraps', 'zh': '蔬菜及其残渣'}, 'search_term': 'vegetables scraps', 'category_key': 'burnable', 'tips': {'ja': '土を落とす', 'en': 'Remove soil', 'zh': '清除泥土'}},
    {'keyword': {'ja': '甘いもの', 'en': 'Sweet Food', 'zh': '甘蔗渣'}, 'search_term': 'sweet sugarcane', 'category_key': 'burnable', 'tips': {'ja': '小さく切る', 'en': 'Cut small', 'zh': '切小块'}},
    {'keyword': {'ja': '油脂類', 'en': 'Cooking Oil', 'zh': '油烟机油脂'}, 'search_term': 'cooking oil grease', 'category_key': 'burnable', 'tips': {'ja': '紙に吸わせる', 'en': 'Absorb with paper', 'zh': '用纸吸收'}},
    {'keyword': {'ja': '植物', 'en': 'Plants', 'zh': '花卉'}, 'search_term': 'flowers plants', 'category_key': 'burnable', 'tips': {'ja': '土を落とす', 'en': 'Remove soil', 'zh': '去除泥土'}},
    {'keyword': {'ja': '仙人掌', 'en': 'Cactus', 'zh': '仙人球'}, 'search_term': 'cactus succulent', 'category_key': 'burnable', 'tips': {'ja': '土を落とす', 'en': 'Remove soil', 'zh': '去除泥土'}},
    {'keyword': {'ja': 'ケーキ', 'en': 'Cake', 'zh': '蛋糕'}, 'search_term': 'cake dessert', 'category_key': 'burnable', 'tips': {'ja': 'そのまま', 'en': 'As is', 'zh': '直接投放'}},
    {'keyword': {'ja': 'クッキー', 'en': 'Cookies', 'zh': '饼干'}, 'search_term': 'cookies biscuits', 'category_key': 'burnable', 'tips': {'ja': 'そのまま', 'en': 'As is', 'zh': '直接投放'}},
    {'keyword': {'ja': '動物の内臓', 'en': 'Animal Organs', 'zh': '动物内脏'}, 'search_term': 'organs meat', 'category_key': 'burnable', 'tips': {'ja': '衛生に注意', 'en': 'Handle hygienically', 'zh': '注意卫生'}},
    {'keyword': {'ja': 'りんごの芯', 'en': 'Apple Core', 'zh': '苹果核'}, 'search_term': 'apple core', 'category_key': 'burnable', 'tips': {'ja': 'そのまま', 'en': 'As is', 'zh': '直接投放'}},
    {'keyword': {'ja': '鶏卵・鶏殻', 'en': 'Egg Shells', 'zh': '鸡蛋和壳'}, 'search_term': 'egg shell', 'category_key': 'burnable', 'tips': {'ja': '殻も燃やす', 'en': 'Shells are burnable', 'zh': '蛋壳可燃'}},
    {'keyword': {'ja': '中薬材', 'en': 'Chinese Medicine', 'zh': '中药药渣'}, 'search_term': 'herbal medicine', 'category_key': 'burnable', 'tips': {'ja': '乾燥させる', 'en': 'Dry first', 'zh': '晾干处理'}},
    {'keyword': {'ja': '豆類', 'en': 'Beans', 'zh': '豆类'}, 'search_term': 'beans legumes', 'category_key': 'burnable', 'tips': {'ja': 'そのまま', 'en': 'As is', 'zh': '直接投放'}},
    {'keyword': {'ja': '廃食用油', 'en': 'Used Cooking Oil', 'zh': '废弃食用油'}, 'search_term': 'cooking oil waste', 'category_key': 'burnable', 'tips': {'ja': '固めるか紙に吸収', 'en': 'Solidify or absorb', 'zh': '凝固后或用纸吸收'}},
    {'keyword': {'ja': 'チョコレート', 'en': 'Chocolate', 'zh': '过期巧克力'}, 'search_term': 'chocolate expired', 'category_key': 'burnable', 'tips': {'ja': 'そのまま', 'en': 'As is', 'zh': '直接投放'}},
    {'keyword': {'ja': 'エビの殻', 'en': 'Shrimp Shells', 'zh': '小龙虾'}, 'search_term': 'shrimp shells lobster', 'category_key': 'burnable', 'tips': {'ja': '水分を切る', 'en': 'Remove moisture', 'zh': '沥干水分'}},
    {'keyword': {'ja': 'カニ殻', 'en': 'Crab Shells', 'zh': '螃蟹壳'}, 'search_term': 'crab shells', 'category_key': 'burnable', 'tips': {'ja': '水分を切る', 'en': 'Remove moisture', 'zh': '沥干水分'}},
    {'keyword': {'ja': '魚の骨', 'en': 'Fish Bones', 'zh': '鱼刺'}, 'search_term': 'fish bones', 'category_key': 'burnable', 'tips': {'ja': '紙に包む', 'en': 'Wrap in paper', 'zh': '用纸包裹'}},
    {'keyword': {'ja': '鳥の爪', 'en': 'Chicken Claws', 'zh': '吃剩的鸡爪'}, 'search_term': 'chicken claws', 'category_key': 'burnable', 'tips': {'ja': '水分を切る', 'en': 'Remove moisture', 'zh': '沥干水分'}},
    {'keyword': {'ja': '麺類', 'en': 'Noodles', 'zh': '干脆面'}, 'search_term': 'noodles instant', 'category_key': 'burnable', 'tips': {'ja': 'そのまま', 'en': 'As is', 'zh': '直接投放'}},
    {'keyword': {'ja': 'スイカ', 'en': 'Watermelon', 'zh': '西瓜籽'}, 'search_term': 'watermelon seeds', 'category_key': 'burnable', 'tips': {'ja': '小さく切る', 'en': 'Cut small', 'zh': '切小块'}},
    {'keyword': {'ja': 'コーヒー粉', 'en': 'Coffee Grounds', 'zh': '咖啡伴侣粉'}, 'search_term': 'coffee grounds', 'category_key': 'burnable', 'tips': {'ja': '乾燥させる', 'en': 'Dry first', 'zh': '晾干处理'}},
    {'keyword': {'ja': 'タピオカ', 'en': 'Tapioca Pearls', 'zh': '奶茶中的珍珠'}, 'search_term': 'tapioca boba', 'category_key': 'burnable', 'tips': {'ja': 'そのまま', 'en': 'As is', 'zh': '直接投放'}},
    {'keyword': {'ja': '落ち葉', 'en': 'Fallen Leaves', 'zh': '树叶'}, 'search_term': 'leaves', 'category_key': 'burnable', 'tips': {'ja': '土を落とす', 'en': 'Remove soil', 'zh': '去除泥土'}},
    {'keyword': {'ja': 'とうもろこし', 'en': 'Corn', 'zh': '粽子馅'}, 'search_term': 'corn kernels', 'category_key': 'burnable', 'tips': {'ja': 'そのまま', 'en': 'As is', 'zh': '直接投放'}},
    
    # 其他可燃类
    {'keyword': {'ja': 'ティッシュ', 'en': 'Tissues', 'zh': '纸巾'}, 'search_term': 'tissue', 'category_key': 'burnable', 'tips': {'ja': 'そのまま', 'en': 'As is', 'zh': '直接投放'}},
    {'keyword': {'ja': '紙おむつ', 'en': 'Diapers', 'zh': '纸尿裤'}, 'search_term': 'diapers', 'category_key': 'burnable', 'tips': {'ja': '汚物を取り除く', 'en': 'Remove waste', 'zh': '清除排泄物'}},
    {'keyword': {'ja': '枝・草', 'en': 'Branches/Grass', 'zh': '树枝/草'}, 'search_term': 'branches grass', 'category_key': 'burnable', 'tips': {'ja': '50cm以下に切る', 'en': 'Cut under 50cm', 'zh': '切短至50cm以下'}},
    {'keyword': {'ja': 'マスク', 'en': 'Face Mask', 'zh': '健康市民使用的口罩'}, 'search_term': 'mask face', 'category_key': 'burnable', 'tips': {'ja': '使い捨て', 'en': 'Disposable', 'zh': '一次性使用'}},
    {'keyword': {'ja': '紙箱（汚れた）', 'en': 'Dirty Cardboard', 'zh': '餐饮外卖包装盒'}, 'search_term': 'takeaway box dirty', 'category_key': 'burnable', 'tips': {'ja': '汚れているもの', 'en': 'When contaminated', 'zh': '油污严重的'}},
    {'keyword': {'ja': 'コーヒーカップ', 'en': 'Coffee Cup', 'zh': '用过的纸杯'}, 'search_term': 'coffee cup paper', 'category_key': 'burnable', 'tips': {'ja': '紙コップ', 'en': 'Paper cups', 'zh': '纸质杯子'}},
    {'keyword': {'ja': 'ココナッツ', 'en': 'Coconut', 'zh': '椰子壳'}, 'search_term': 'coconut shell', 'category_key': 'burnable', 'tips': {'ja': '殻も燃やす', 'en': 'Shell is burnable', 'zh': '椰壳可燃'}},
    {'keyword': {'ja': 'ドリアン', 'en': 'Durian', 'zh': '榴莲壳'}, 'search_term': 'durian shell', 'category_key': 'burnable', 'tips': {'ja': '小さく切る', 'en': 'Cut into pieces', 'zh': '切小块'}},
    {'keyword': {'ja': '餐巾紙', 'en': 'Napkins', 'zh': '餐巾纸'}, 'search_term': 'napkins table', 'category_key': 'burnable', 'tips': {'ja': 'そのまま', 'en': 'As is', 'zh': '直接投放'}},
    {'keyword': {'ja': 'ラップフィルム', 'en': 'Plastic Wrap', 'zh': '保鲜膜'}, 'search_term': 'plastic wrap film', 'category_key': 'burnable', 'tips': {'ja': '汚れたもの', 'en': 'When contaminated', 'zh': '污染的保鲜膜'}},
    {'keyword': {'ja': '紙袋', 'en': 'Paper Bags', 'zh': '塑料袋'}, 'search_term': 'plastic bags', 'category_key': 'burnable', 'tips': {'ja': '汚れているもの', 'en': 'When dirty', 'zh': '污染的袋子'}},
    {'keyword': {'ja': 'トイレットペーパー', 'en': 'Toilet Paper', 'zh': '卫生间纸张'}, 'search_term': 'toilet paper tissue', 'category_key': 'burnable', 'tips': {'ja': 'そのまま', 'en': 'As is', 'zh': '直接投放'}},
    {'keyword': {'ja': 'おむつ', 'en': 'Baby Diapers', 'zh': '纸尿裤'}, 'search_term': 'baby diapers', 'category_key': 'burnable', 'tips': {'ja': '汚物を取り除く', 'en': 'Remove waste', 'zh': '清除排泄物'}},
    {'keyword': {'ja': 'ペン', 'en': 'Pens', 'zh': '笔'}, 'search_term': 'pen pencil', 'category_key': 'burnable', 'tips': {'ja': 'プラ製', 'en': 'Plastic pens', 'zh': '塑料笔'}},
    {'keyword': {'ja': '髪の毛', 'en': 'Hair', 'zh': '头发'}, 'search_term': 'hair', 'category_key': 'burnable', 'tips': {'ja': 'そのまま', 'en': 'As is', 'zh': '直接投放'}},
    {'keyword': {'ja': 'シュレッダー紙', 'en': 'Shredded Paper', 'zh': '污损纸张'}, 'search_term': 'shredded paper', 'category_key': 'burnable', 'tips': {'ja': '細かい紙', 'en': 'Small paper pieces', 'zh': '碎纸片'}},
    {'keyword': {'ja': 'レンガ', 'en': 'Brick Scraps', 'zh': '破碎砖瓦'}, 'search_term': 'brick fragments', 'category_key': 'burnable', 'tips': {'ja': '小さな破片', 'en': 'Small fragments', 'zh': '小块碎片'}},
    {'keyword': {'ja': 'タバコ', 'en': 'Cigarette Butts', 'zh': '烟蒂'}, 'search_term': 'cigarette butts', 'category_key': 'burnable', 'tips': {'ja': '完全に消す', 'en': 'Extinguish completely', 'zh': '完全熄灭'}},
    {'keyword': {'ja': '陶器破片', 'en': 'Pottery Scraps', 'zh': '橡皮泥'}, 'search_term': 'clay pottery', 'category_key': 'burnable', 'tips': {'ja': '小さな破片', 'en': 'Small pieces', 'zh': '小块'}},

    # ===== 资源ごみ（资源垃圾）=====
    {'keyword': {'ja': 'ペットボトル', 'en': 'PET Bottles', 'zh': '塑料瓶'}, 'search_term': 'pet bottles plastic', 'category_key': 'resource', 'tips': {'ja': 'キャップ・ラベル外す', 'en': 'Remove cap/label', 'zh': '去盖去标签'}},
    {'keyword': {'ja': '空き缶', 'en': 'Cans', 'zh': '易拉罐'}, 'search_term': 'cans aluminum', 'category_key': 'resource', 'tips': {'ja': '中をすすぐ', 'en': 'Rinse inside', 'zh': '清洗'}},
    {'keyword': {'ja': '空きびん', 'en': 'Glass Bottles', 'zh': '玻璃瓶'}, 'search_term': 'glass bottles', 'category_key': 'resource', 'tips': {'ja': 'キャップ取る', 'en': 'Remove cap', 'zh': '去盖'}},
    {'keyword': {'ja': '段ボール', 'en': 'Cardboard', 'zh': '纸箱'}, 'search_term': 'cardboard', 'category_key': 'resource', 'tips': {'ja': 'たたんで束ねる', 'en': 'Flatten and bundle', 'zh': '压扁捆扎'}},
    {'keyword': {'ja': '新聞・雑誌', 'en': 'Newspaper/Mags', 'zh': '报纸/杂志'}, 'search_term': 'newspaper magazine', 'category_key': 'resource', 'tips': {'ja': '束ねる', 'en': 'Bundle', 'zh': '捆扎'}},
    {'keyword': {'ja': '宅急便箱', 'en': 'Express Box', 'zh': '快递盒'}, 'search_term': 'express delivery box', 'category_key': 'resource', 'tips': {'ja': 'テープを剥がす', 'en': 'Remove tape', 'zh': '撕掉胶带'}},
    {'keyword': {'ja': 'タバコ箱', 'en': 'Cigarette Box', 'zh': '烟盒'}, 'search_term': 'cigarette box', 'category_key': 'resource', 'tips': {'ja': '紙箱', 'en': 'Paper box', 'zh': '纸盒'}},
    {'keyword': {'ja': '紙袋', 'en': 'Paper Bags', 'zh': '纸袋'}, 'search_term': 'paper bag clean', 'category_key': 'resource', 'tips': {'ja': 'きれいなもの', 'en': 'When clean', 'zh': '干净的纸袋'}},
    {'keyword': {'ja': '封筒', 'en': 'Envelopes', 'zh': '信封'}, 'search_term': 'envelope mail', 'category_key': 'resource', 'tips': {'ja': '窓を取り除く', 'en': 'Remove windows', 'zh': '去除塑料窗口'}},
    {'keyword': {'ja': '書籍', 'en': 'Books', 'zh': '旧书籍'}, 'search_term': 'books old', 'category_key': 'resource', 'tips': {'ja': '束ねる', 'en': 'Bundle together', 'zh': '捆扎'}},
    {'keyword': {'ja': 'ガラスコップ', 'en': 'Glass Cups', 'zh': '玻璃杯'}, 'search_term': 'glass cup', 'category_key': 'resource', 'tips': {'ja': 'きれいに洗う', 'en': 'Wash clean', 'zh': '清洗干净'}},
    {'keyword': {'ja': 'ワインボトル', 'en': 'Wine Bottles', 'zh': '酒瓶'}, 'search_term': 'wine bottle', 'category_key': 'resource', 'tips': {'ja': 'ラベル剥がす', 'en': 'Remove labels', 'zh': '撕掉标签'}},
    {'keyword': {'ja': '砕玻璃', 'en': 'Broken Glass', 'zh': '碎玻璃'}, 'search_term': 'broken glass', 'category_key': 'resource', 'tips': {'ja': '紙に包む', 'en': 'Wrap in paper', 'zh': '用纸包裹'}},
    {'keyword': {'ja': '無地カード', 'en': 'Toy Cards', 'zh': '易拉罐'}, 'search_term': 'aluminum cans', 'category_key': 'resource', 'tips': {'ja': '中身を空にする', 'en': 'Empty contents', 'zh': '清空内容物'}},
    {'keyword': {'ja': '毛绒玩具', 'en': 'Plush Toys', 'zh': '毛绒玩具'}, 'search_term': 'plush toys stuffed', 'category_key': 'resource', 'tips': {'ja': 'リサイクル', 'en': 'Recyclable', 'zh': '可回收利用'}},
    {'keyword': {'ja': 'プラグ', 'en': 'Phone Plugs', 'zh': '插座'}, 'search_term': 'electrical plug', 'category_key': 'resource', 'tips': {'ja': 'コード切断', 'en': 'Cut cord', 'zh': '切断电线'}},
    {'keyword': {'ja': '携帯電話', 'en': 'Mobile Phone', 'zh': '手机'}, 'search_term': 'mobile phone cell', 'category_key': 'resource', 'tips': {'ja': 'データ削除', 'en': 'Delete data first', 'zh': '先删除数据'}},
    {'keyword': {'ja': '古い服', 'en': 'Old Clothes', 'zh': '旧衣服'}, 'search_term': 'old clothes', 'category_key': 'cloth', 'tips': {'ja': '洗濯してから', 'en': 'Wash first', 'zh': '清洗后投放'}},
    {'keyword': {'ja': '完整な鏡', 'en': 'Mirrors', 'zh': '完整的镜子'}, 'search_term': 'mirror intact', 'category_key': 'resource', 'tips': {'ja': '保護包装', 'en': 'Protective wrap', 'zh': '保护性包装'}},
    {'keyword': {'ja': '牛奶瓶', 'en': 'Milk Bottles', 'zh': '牛奶瓶'}, 'search_term': 'milk bottle', 'category_key': 'resource', 'tips': {'ja': 'よく洗う', 'en': 'Wash thoroughly', 'zh': '彻底清洗'}},
    {'keyword': {'ja': '牛奶包装盒', 'en': 'Milk Carton', 'zh': '牛奶利乐包装盒'}, 'search_term': 'milk carton tetra', 'category_key': 'resource', 'tips': {'ja': '切り開いて洗う', 'en': 'Cut open and wash', 'zh': '剪开清洗'}},
    {'keyword': {'ja': 'トランプ', 'en': 'Playing Cards', 'zh': '纸牌'}, 'search_term': 'playing cards', 'category_key': 'resource', 'tips': {'ja': '紙製', 'en': 'Paper cards', 'zh': '纸制卡牌'}},
    {'keyword': {'ja': 'ダンベル', 'en': 'Dumbbells', 'zh': '健身器材'}, 'search_term': 'fitness equipment dumbbell', 'category_key': 'resource', 'tips': {'ja': '金属部分', 'en': 'Metal parts', 'zh': '金属部件'}},
    {'keyword': {'ja': 'パソコン', 'en': 'Computer', 'zh': '电脑机箱'}, 'search_term': 'computer desktop', 'category_key': 'resource', 'tips': {'ja': 'データ消去', 'en': 'Erase data', 'zh': '清除数据'}},
    {'keyword': {'ja': 'ハンガー', 'en': 'Hangers', 'zh': '塑料衣架'}, 'search_term': 'clothes hanger', 'category_key': 'resource', 'tips': {'ja': 'プラ製は分別', 'en': 'Sort by material', 'zh': '按材质分类'}},
    {'keyword': {'ja': 'CD/DVD', 'en': 'CDs/DVDs', 'zh': 'CD塑料盒'}, 'search_term': 'cd dvd disc', 'category_key': 'resource', 'tips': {'ja': 'ケースと分ける', 'en': 'Separate from case', 'zh': '与盒子分开'}},
    {'keyword': {'ja': '革靴', 'en': 'Leather Shoes', 'zh': '旧皮鞋'}, 'search_term': 'leather shoes', 'category_key': 'resource', 'tips': {'ja': '金属部品外す', 'en': 'Remove metal parts', 'zh': '去除金属部件'}},
    {'keyword': {'ja': 'アイロン', 'en': 'Iron', 'zh': '电熨斗'}, 'search_term': 'iron clothes', 'category_key': 'resource', 'tips': {'ja': 'コード切断', 'en': 'Cut cord', 'zh': '切断电线'}},
    {'keyword': {'ja': 'ヘアドライヤー', 'en': 'Hair Dryer', 'zh': '麦克风'}, 'search_term': 'microphone hair dryer', 'category_key': 'resource', 'tips': {'ja': 'コード切断', 'en': 'Cut cord', 'zh': '切断电线'}},

    # ===== 有害・危険（有害垃圾）=====
    {'keyword': {'ja': '乾電池', 'en': 'Dry Batteries', 'zh': '废锂电池'}, 'search_term': 'battery lithium', 'category_key': 'hazardous', 'tips': {'ja': '絶縁する', 'en': 'Insulate terminals', 'zh': '绝缘处理'}},
    {'keyword': {'ja': '鉛蓄電池', 'en': 'Lead Batteries', 'zh': '废镍镉电池'}, 'search_term': 'lead battery', 'category_key': 'hazardous', 'tips': {'ja': '専門処理', 'en': 'Professional disposal', 'zh': '专业处理'}},
    {'keyword': {'ja': 'ニカド電池', 'en': 'NiCad Batteries', 'zh': '废氧化汞电池'}, 'search_term': 'nicad mercury battery', 'category_key': 'hazardous', 'tips': {'ja': '回収ボックスへ', 'en': 'Collection box', 'zh': '投入回收箱'}},
    {'keyword': {'ja': 'ニッケル電池', 'en': 'Nickel Batteries', 'zh': '废铅蓄电池'}, 'search_term': 'nickel battery', 'category_key': 'hazardous', 'tips': {'ja': '絶縁して回収', 'en': 'Insulate and recycle', 'zh': '绝缘后回收'}},
    {'keyword': {'ja': '期限切れ薬品', 'en': 'Expired Medicine', 'zh': '过期药品及其包装物'}, 'search_term': 'expired medicine', 'category_key': 'hazardous', 'tips': {'ja': '薬局回収', 'en': 'Pharmacy collection', 'zh': '药店回收'}},
    {'keyword': {'ja': '消毒液', 'en': 'Disinfectant', 'zh': '消毒液'}, 'search_term': 'disinfectant sanitizer', 'category_key': 'hazardous', 'tips': {'ja': '使い切る', 'en': 'Use completely', 'zh': '用尽后投放'}},
    {'keyword': {'ja': 'ペンキ', 'en': 'Paint', 'zh': '油漆'}, 'search_term': 'paint', 'category_key': 'hazardous', 'tips': {'ja': '固めてから', 'en': 'Solidify first', 'zh': '凝固后处理'}},
    {'keyword': {'ja': '油料桶', 'en': 'Oil Container', 'zh': '油漆桶'}, 'search_term': 'oil container paint', 'category_key': 'hazardous', 'tips': {'ja': 'よく洗浄', 'en': 'Clean thoroughly', 'zh': '彻底清洗'}},
    {'keyword': {'ja': '殺虫剤', 'en': 'Insecticide', 'zh': '杀虫剂'}, 'search_term': 'insecticide pesticide', 'category_key': 'hazardous', 'tips': {'ja': '使い切る', 'en': 'Use completely', 'zh': '用尽后投放'}},
    {'keyword': {'ja': '消毒剂包装', 'en': 'Disinfectant Package', 'zh': '消毒剂及其包装物'}, 'search_term': 'disinfectant package', 'category_key': 'hazardous', 'tips': {'ja': '空にしてから', 'en': 'Empty first', 'zh': '排空后投放'}},
    {'keyword': {'ja': 'フィルム', 'en': 'Photo Film', 'zh': '废胶片'}, 'search_term': 'photo film', 'category_key': 'hazardous', 'tips': {'ja': '現像所回収', 'en': 'Photo lab collection', 'zh': '照相馆回收'}},
    {'keyword': {'ja': '省エネ電球', 'en': 'Energy Saving Bulb', 'zh': '废节能灯'}, 'search_term': 'energy saving bulb', 'category_key': 'hazardous', 'tips': {'ja': 'ケースに入れる', 'en': 'Put in protective case', 'zh': '放入保护套'}},
    {'keyword': {'ja': '化粧品', 'en': 'Cosmetics', 'zh': '咳嗽药水瓶'}, 'search_term': 'cosmetics medicine bottle', 'category_key': 'hazardous', 'tips': {'ja': '中身を使い切る', 'en': 'Use up contents', 'zh': '用完内容物'}},
    {'keyword': {'ja': '目薬', 'en': 'Eye Drops', 'zh': '滴眼液'}, 'search_term': 'eye drops', 'category_key': 'hazardous', 'tips': {'ja': 'プラ容器注意', 'en': 'Mind plastic container', 'zh': '注意塑料容器'}},
    {'keyword': {'ja': '止痛膏', 'en': 'Pain Relief', 'zh': '止痛膏'}, 'search_term': 'pain relief cream', 'category_key': 'hazardous', 'tips': {'ja': '使い切る', 'en': 'Use completely', 'zh': '用完后投放'}},
    {'keyword': {'ja': '老鼠薬', 'en': 'Rat Poison', 'zh': '老鼠药'}, 'search_term': 'rat poison rodenticide', 'category_key': 'hazardous', 'tips': {'ja': '極めて危険', 'en': 'Extremely dangerous', 'zh': '极其危险'}},
    {'keyword': {'ja': '薬品', 'en': 'Medicine', 'zh': '药品'}, 'search_term': 'medicine drugs', 'category_key': 'hazardous', 'tips': {'ja': '期限確認', 'en': 'Check expiration', 'zh': '检查有效期'}},
    {'keyword': {'ja': '萤光棒', 'en': 'Glow Stick', 'zh': '荧光棒'}, 'search_term': 'glow stick', 'category_key': 'hazardous', 'tips': {'ja': '化学物質注意', 'en': 'Contains chemicals', 'zh': '含化学物质'}},
    {'keyword': {'ja': '指甲油', 'en': 'Nail Polish', 'zh': '过期指甲油'}, 'search_term': 'nail polish', 'category_key': 'hazardous', 'tips': {'ja': '使い切る', 'en': 'Use completely', 'zh': '用尽后投放'}},
    {'keyword': {'ja': '過期化粧品', 'en': 'Expired Cosmetics', 'zh': '过期化妆睫浆'}, 'search_term': 'expired cosmetics mascara', 'category_key': 'hazardous', 'tips': {'ja': '期限切れ注意', 'en': 'Mind expiration', 'zh': '注意过期时间'}},
    {'keyword': {'ja': '農薬', 'en': 'Pesticides', 'zh': '废农药'}, 'search_term': 'pesticide agricultural', 'category_key': 'hazardous', 'tips': {'ja': '専門回収', 'en': 'Professional collection', 'zh': '专业回收'}},
    {'keyword': {'ja': 'LED電球', 'en': 'LED Bulbs', 'zh': '含汞的LED灯'}, 'search_term': 'led bulb mercury', 'category_key': 'hazardous', 'tips': {'ja': '水銀含有', 'en': 'Contains mercury', 'zh': '含汞成分'}},
    {'keyword': {'ja': '白熱電球', 'en': 'Incandescent Bulb', 'zh': '废日光灯管'}, 'search_term': 'fluorescent incandescent bulb', 'category_key': 'hazardous', 'tips': {'ja': 'ケースに入れる', 'en': 'Put in case', 'zh': '放入套管'}},
    {'keyword': {'ja': '感光紙', 'en': 'Photo Paper', 'zh': '废相纸'}, 'search_term': 'photo paper', 'category_key': 'hazardous', 'tips': {'ja': '化学処理', 'en': 'Chemical processing', 'zh': '化学处理'}},
    {'keyword': {'ja': '水銀体温計', 'en': 'Mercury Thermometer', 'zh': '水银温度计'}, 'search_term': 'mercury thermometer', 'category_key': 'hazardous', 'tips': {'ja': '水銀漏れ注意', 'en': 'Avoid mercury leaks', 'zh': '防止水银泄露'}},
    {'keyword': {'ja': '血圧計', 'en': 'Blood Pressure Monitor', 'zh': '废血压计'}, 'search_term': 'blood pressure monitor', 'category_key': 'hazardous', 'tips': {'ja': '水銀式は有害', 'en': 'Mercury type hazardous', 'zh': '水银式有害'}},

    # ===== 不燃ごみ（不可燃垃圾）=====
    {'keyword': {'ja': 'スプレー缶', 'en': 'Spray Cans', 'zh': '喷雾罐'}, 'search_term': 'spray can aerosol', 'category_key': 'non_burnable', 'tips': {'ja': '使い切る', 'en': 'Use up completely', 'zh': '彻底用尽'}},
    {'keyword': {'ja': 'ガラス製品', 'en': 'Glass Items', 'zh': '玻璃制品'}, 'search_term': 'glass items', 'category_key': 'non_burnable', 'tips': {'ja': '厚紙に包む', 'en': 'Wrap in paper', 'zh': '厚纸包裹'}},
    {'keyword': {'ja': '金属類', 'en': 'Metal Items', 'zh': '金属类'}, 'search_term': 'metal items', 'category_key': 'non_burnable', 'tips': {'ja': '30cm未満', 'en': 'Under 30cm', 'zh': '小于30cm'}},
    {'keyword': {'ja': 'ライター', 'en': 'Lighter', 'zh': '打火机'}, 'search_term': 'lighter', 'category_key': 'non_burnable', 'tips': {'ja': '使い切る', 'en': 'Use up gas', 'zh': '用尽燃气'}},
    {'keyword': {'ja': '傘', 'en': 'Umbrella', 'zh': '雨伞'}, 'search_term': 'umbrella', 'category_key': 'non_burnable', 'tips': {'ja': '布と骨を分別', 'en': 'Separate parts', 'zh': '拆分材质'}},

    # ===== 粗大ごみ（大型垃圾）=====
    {'keyword': {'ja': '家具', 'en': 'Furniture', 'zh': '家具'}, 'search_term': 'furniture', 'category_key': 'oversized', 'tips': {'ja': '粗大ごみ申込', 'en': 'Apply for pickup', 'zh': '申请粗大垃圾回收'}},
    {'keyword': {'ja': '自転車', 'en': 'Bicycle', 'zh': '自行车'}, 'search_term': 'bicycle bike', 'category_key': 'oversized', 'tips': {'ja': '粗大ごみ申込', 'en': 'Apply for pickup', 'zh': '申请粗大垃圾回收'}},
    {'keyword': {'ja': '布団', 'en': 'Futon/Bedding', 'zh': '被褥'}, 'search_term': 'futon bedding', 'category_key': 'oversized', 'tips': {'ja': '畳んで縛る', 'en': 'Fold and tie', 'zh': '折叠捆扎'}},

    # ===== プラ容器（塑料容器包装）=====
    {'keyword': {'ja': 'プラ容器', 'en': 'Plastic Containers', 'zh': '塑料容器'}, 'search_term': 'plastic container', 'category_key': 'plastic', 'tips': {'ja': 'プラマークがあるもの', 'en': 'With plastic mark', 'zh': '带有塑料回收标识'}},
    {'keyword': {'ja': 'お菓子の袋', 'en': 'Snack Bags', 'zh': '零食袋'}, 'search_term': 'snack bag', 'category_key': 'plastic', 'tips': {'ja': 'リサイクルプラ', 'en': 'Recyclable plastic', 'zh': '塑料回收'}},
    {'keyword': {'ja': 'シャンプー容器', 'en': 'Shampoo Bottles', 'zh': '洗发水瓶'}, 'search_term': 'shampoo bottle', 'category_key': 'plastic', 'tips': {'ja': '洗って乾燥', 'en': 'Wash and dry', 'zh': '洗净晾干'}},
]

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="{{ lang }}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>{{ ui.title }}</title>
    <!-- 引入圆润可爱的字体 -->
    <link href="https://fonts.googleapis.com/css2?family=M+PLUS+Rounded+1c:wght@400;500;700&display=swap" rel="stylesheet">
    <style>
        :root {
            /* 薄荷蓝主题 */
            --bg-color: #EBF9FA;       /* 极浅的薄荷背景 */
            --primary-color: #5BCBBB;  /* 清新薄荷绿/蓝主色 */
            --primary-dark: #3EA89A;
            
            --text-main: #4A5568;      /* 柔和的深灰 */
            --text-light: #A0AEC0;
            
            /* 卡通风格配色 */
            --card-bg: #FFFFFF;
            --radius-main: 24px;       /* 大圆角 */
            --radius-sm: 16px;
            --shadow-soft: 4px 8px 25px rgba(168, 204, 200, 0.25); /* 有色阴影 */
            --shadow-hover: 6px 12px 30px rgba(168, 204, 200, 0.4);

            /* 分类颜色（马卡龙色系） */
            --col-burnable: #FF8A80;
            --col-nonburnable: #90A4AE;
            --col-resource: #4DB6AC;
            --col-plastic: #4DD0E1;
            --col-oversized: #FFB74D;
            --col-hazardous: #BA68C8;
        }

        body {
            margin: 0;
            font-family: 'M PLUS Rounded 1c', sans-serif;
            background-color: var(--bg-color);
            color: var(--text-main);
            padding-bottom: 80px;
            background-image: radial-gradient(#D6F1F2 1px, transparent 1px);
            background-size: 20px 20px; /* 点状纹理 */
        }

        /* 顶部导航 */
        .navbar {
            background: rgba(255, 255, 255, 0.9);
            backdrop-filter: blur(10px);
            padding: 15px 20px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            position: sticky; top: 0; z-index: 100;
            box-shadow: 0 4px 20px rgba(0,0,0,0.03);
            border-bottom-left-radius: 20px;
            border-bottom-right-radius: 20px;
        }
        .navbar h1 { 
            margin: 0; font-size: 1.3rem; 
            color: var(--primary-color);
            display: flex; align-items: center; gap: 8px;
            font-weight: 800;
            letter-spacing: 0.05em;
        }
        
        /* 语言切换胶囊 */
        .lang-switch { 
            display: flex; gap: 4px; background: #F0F4F7; 
            padding: 4px; border-radius: 30px; 
        }
        .lang-btn { 
            text-decoration:none; padding: 6px 12px; border-radius: 20px; 
            font-size: 0.8rem; font-weight: bold; color: var(--text-light); border: none;
            transition: all 0.2s;
            cursor: pointer;
        }
        .lang-btn.active { 
            background: white; color: var(--primary-color); 
            box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        }

        .container { max-width: 600px; margin: 0 auto; padding: 25px 20px; }

        /* 区域选择器 (泡泡风格) */
        .ward-selector {
            background: var(--card-bg);
            padding: 8px 10px 8px 20px;
            border-radius: 50px;
            margin-bottom: 25px;
            display: flex; justify-content: space-between; align-items: center;
            box-shadow: var(--shadow-soft);
            border: 2px solid white;
        }
        .ward-label { font-weight: 700; color: var(--primary-dark); font-size: 0.95rem; }
        .ward-select { 
            border: 2px solid #EBF4F4; background: #F8FDFF; 
            padding: 8px 15px; border-radius: 30px; 
            font-size: 0.9rem; font-weight: bold; color: #555;
            outline: none; cursor: pointer;
        }

        /* 📅 日历卡片 */
        .scedule-card {
            background: var(--card-bg);
            border-radius: var(--radius-main);
            padding: 25px 20px;
            margin-bottom: 30px;
            box-shadow: var(--shadow-soft);
            text-align: center;
            position: relative;
            overflow: hidden;
            border: 3px solid white;
        }
        /* 装饰背景圆 */
        .scedule-card::before {
            content:''; position: absolute; top:-20px; right:-20px;
            width: 80px; height: 80px; background: #E0F2F1; border-radius: 50%; z-index: 0;
        }
        
        .schedule-title {
            position: relative; z-index: 1;
            text-align: left; font-weight: 800; font-size: 1.1rem; color: var(--text-main);
            margin-bottom: 15px; display: flex; align-items: center; gap: 8px;
        }
        .schedule-title::before {
            content: '📅'; font-size: 1.2rem;
        }

        .week-grid { display: grid; grid-template-columns: repeat(7, 1fr); gap: 6px; position: relative; z-index: 1; }
        .day-col { 
            padding: 10px 2px; border-radius: 16px; 
            display: flex; flex-direction: column; align-items: center; 
            background: #FAFEFF; border: 1px solid #F0F6F6;
        }
        .day-col.today { 
            background: #E0F7FA; border-color: #B2EBF2; 
            transform: scale(1.05); box-shadow: 0 4px 10px rgba(77,208,225,0.2);
        }
        .day-name { font-size: 0.75rem; color: var(--text-light); font-weight: bold; margin-bottom: 4px; }
        .day-icon { font-size: 1.5rem; height: 30px; line-height: 30px; filter: drop-shadow(0 2px 2px rgba(0,0,0,0.1)); }
        
        /* 🔍 搜索框 (大圆角) */
        .search-container { position: relative; margin-bottom: 30px; }
        .search-input {
            width: 100%; padding: 18px 25px; border-radius: 40px; 
            border: 3px solid white; 
            background: white;
            box-shadow: var(--shadow-soft);
            font-size: 1.05rem; font-weight: bold; color: var(--text-main);
            box-sizing: border-box; outline: none; transition: all 0.3s;
        }
        .search-input:focus {
            box-shadow: var(--shadow-hover);
            transform: translateY(-2px);
            border-color: var(--primary-color);
        }
        .search-input::placeholder { color: #CBD5E0; font-weight: normal; }

        /* 🔘 分类按钮 (卡通风格) */
        .cat-guide-title { 
            font-size: 1rem; font-weight: 800; color: var(--text-main); margin: 30px 0 15px; 
            display: flex; align-items: center; gap: 8px; opacity: 0.8;
        }
        .cat-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 15px; }
        .cat-btn {
            background: white; border: none; border-radius: 24px; padding: 20px 10px;
            display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 8px;
            box-shadow: var(--shadow-soft); cursor: pointer; transition: all 0.2s;
            position: relative; top: 0;
            border-bottom: 4px solid #F0F4F8; /* 3D按钮效果 */
        }
        .cat-btn:active { top: 3px; border-bottom-width: 0; box-shadow: none; }
        .cat-emoji { 
            font-size: 2.2rem; 
            background: #F8FAFC; width: 60px; height: 60px; 
            display: flex; align-items: center; justify-content: center; 
            border-radius: 50%;
            transition: transform 0.2s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        }
        .cat-btn:hover .cat-emoji { transform: scale(1.15) rotate(5deg); }
        
        .cat-name { font-size: 0.85rem; font-weight: 700; color: #718096; }

        /* 分类特定色 */
        .cat-btn[data-cat="burnable"] .cat-emoji { background: #FFEBEE; }
        .cat-btn[data-cat="non_burnable"] .cat-emoji { background: #ECEFF1; }
        .cat-btn[data-cat="resource"] .cat-emoji { background: #E0F2F1; }
        .cat-btn[data-cat="plastic"] .cat-emoji { background: #E0F7FA; }
        .cat-btn[data-cat="oversized"] .cat-emoji { background: #FFF3E0; }
        .cat-btn[data-cat="hazardous"] .cat-emoji { background: #F3E5F5; }

        /* 📜 结果卡片 */
        #live-results { display: flex; flex-direction: column; gap: 15px; }
        .result-card {
            background: white; padding: 18px 24px; border-radius: 20px;
            box-shadow: var(--shadow-soft);
            display: flex; justify-content: space-between; align-items: center;
            border-left: 8px solid #ccc;
            animation: popIn 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        }
        @keyframes popIn { from { opacity: 0; transform: scale(0.9); } to { opacity: 1; transform: scale(1); } }
        
        .item-name { font-weight: 800; font-size: 1.15rem; color: var(--text-main); margin-bottom: 4px; }
        .item-tip { font-size: 0.85rem; color: #999; font-weight: 500; }
        
        .cat-badge { 
            padding: 6px 14px; border-radius: 20px; 
            font-size: 0.8rem; font-weight: 800;
        }

        .cat-burnable { border-left-color: var(--col-burnable); }
        .cat-burnable .cat-badge { background: #FFEBEE; color: var(--col-burnable); }

        .cat-resource { border-left-color: var(--col-resource); }
        .cat-resource .cat-badge { background: #E0F2F1; color: var(--col-resource); }

        .cat-non_burnable { border-left-color: var(--col-nonburnable); }
        .cat-non_burnable .cat-badge { background: #ECEFF1; color: var(--col-nonburnable); }

        .cat-plastic { border-left-color: var(--col-plastic); }
        .cat-plastic .cat-badge { background: #E0F7FA; color: var(--col-plastic); }
        
        .cat-hazardous { border-left-color: var(--col-hazardous); }
        .cat-hazardous .cat-badge { background: #F3E5F5; color: var(--col-hazardous); }
        
        .cat-oversized { border-left-color: var(--col-oversized); }
        .cat-oversized .cat-badge { background: #FFF3E0; color: var(--col-oversized); }

        .empty-state { text-align: center; color: var(--text-light); margin-top: 40px; font-weight: bold; }
        
        /* 📸 相机功能 */
        .feature-buttons {
            display: flex; gap: 10px; margin-bottom: 20px;
        }
        .feature-btn {
            flex: 1; background: white; border: none; border-radius: 20px;
            padding: 12px 16px; font-weight: 700; font-size: 0.9rem;
            box-shadow: var(--shadow-soft); cursor: pointer;
            transition: all 0.2s; color: var(--text-main);
            border-bottom: 3px solid #F0F4F8;
        }
        .feature-btn:hover { transform: translateY(-1px); box-shadow: var(--shadow-hover); }
        .feature-btn:active { top: 2px; border-bottom-width: 0; }
        
        .modal {
            display: none; position: fixed; z-index: 1000; left: 0; top: 0;
            width: 100%; height: 100%; background: rgba(0,0,0,0.8);
            backdrop-filter: blur(5px);
        }
        .modal-content {
            position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%);
            background: white; border-radius: 24px; padding: 30px;
            max-width: 400px; width: 90%; max-height: 90vh; overflow-y: auto;
        }
        .modal-header {
            display: flex; justify-content: space-between; align-items: center;
            margin-bottom: 20px;
        }
        .modal-title { font-size: 1.3rem; font-weight: 800; color: var(--primary-color); }
        .close-btn {
            background: none; border: none; font-size: 1.5rem; cursor: pointer;
            color: #999; padding: 5px;
        }
        
        /* 相机界面 */
        .camera-container { text-align: center; }
        .camera-preview {
            width: 100%; max-width: 300px; height: 200px;
            border: 3px dashed #ddd; border-radius: 12px;
            display: flex; align-items: center; justify-content: center;
            margin: 20px auto; background: #f8f9fa; position: relative;
            overflow: hidden;
        }
        .camera-input {
            position: absolute; opacity: 0; width: 100%; height: 100%;
            cursor: pointer;
        }
        .preview-image {
            width: 100%; height: 100%; object-fit: cover; border-radius: 8px;
        }
        .camera-placeholder {
            color: #999; font-size: 0.9rem; text-align: center;
        }
        .analyze-btn {
            background: var(--primary-color); color: white; border: none;
            border-radius: 25px; padding: 12px 30px; font-weight: 700;
            cursor: pointer; margin-top: 15px; transition: all 0.2s;
        }
        .analyze-btn:hover { background: var(--primary-dark); }
        .analyze-btn:disabled { background: #ccc; cursor: not-allowed; }
        
        /* 设置界面 */
        .settings-group { margin-bottom: 20px; }
        .settings-label {
            display: block; font-weight: 700; margin-bottom: 8px;
            color: var(--text-main);
        }
        .settings-checkbox {
            margin-right: 8px;
        }
        .settings-time {
            width: 100%; padding: 10px 15px; border: 2px solid #eee;
            border-radius: 12px; font-size: 1rem;
        }
        .save-btn {
            background: var(--primary-color); color: white; border: none;
            border-radius: 25px; padding: 12px 25px; font-weight: 700;
            cursor: pointer; width: 100%; transition: all 0.2s;
        }
        .save-btn:hover { background: var(--primary-dark); }
        
        /* 识别结果 */
        .recognition-results {
            margin-top: 20px;
        }
        .recognition-item {
            background: #f8f9fa; padding: 15px; border-radius: 12px;
            margin-bottom: 10px; border-left: 4px solid var(--primary-color);
        }
        .confidence {
            font-size: 0.8rem; color: #666; margin-top: 5px;
        }
    </style>
</head>
<body>

    <div class="navbar">
        <h1>🧸 {{ ui.title }}</h1>
        <div class="lang-switch">
            <a href="/?lang=ja" class="lang-btn {% if lang == 'ja' %}active{% endif %}">JP</a>
            <a href="/?lang=en" class="lang-btn {% if lang == 'en' %}active{% endif %}">EN</a>
            <a href="/?lang=zh" class="lang-btn {% if lang == 'zh' %}active{% endif %}">CN</a>
        </div>
    </div>

    <div class="container">
        
        <div class="ward-selector">
            <span class="ward-label">📍 {{ ui.ward_select_label }}</span>
            <select id="wardSelect" class="ward-select">
                {% for ward in wards %}
                <option value="{{ ward.id }}">{{ ward.name }}</option>
                {% endfor %}
            </select>
        </div>

        <div class="scedule-card" id="scheduleCard">
            <div class="schedule-title">
                {{ ui.week_title }} <span id="currentWardName" style="font-weight:normal; color:#A0AEC0; font-size:0.8em; margin-left: auto;"></span>
            </div>
            <div class="week-grid" id="weekGrid"></div>
        </div>

        <div class="feature-buttons">
            <button class="feature-btn" onclick="openCamera()">
                {{ ui.camera_btn }}
            </button>
            <button class="feature-btn" onclick="openSettings()">
                {{ ui.notification_btn }}
            </button>
        </div>

        <div class="search-container">
            <input type="text" id="searchInput" class="search-input" 
                   placeholder="🔍 {{ ui.search_placeholder }}" autocomplete="off">
        </div>
        
        <div id="live-results"></div>

        <div id="category-nav">
            <div class="cat-guide-title">
                ✨ {{ ui.cat_guide_title }}
            </div>
            
            <div class="cat-grid">
                <button class="cat-btn" onclick="filterCat('burnable')" data-cat="burnable">
                    <span class="cat-emoji">🔥</span>
                    <span class="cat-name">{{ ui.types.burnable }}</span>
                </button>
                <button class="cat-btn" onclick="filterCat('non_burnable')" data-cat="non_burnable">
                    <span class="cat-emoji">🧱</span>
                    <span class="cat-name">{{ ui.types.non_burnable }}</span>
                </button>
                <button class="cat-btn" onclick="filterCat('resource')" data-cat="resource">
                    <span class="cat-emoji">🧴</span>
                    <span class="cat-name">{{ ui.types.resource }}</span>
                </button>
                <button class="cat-btn" onclick="filterCat('plastic')" data-cat="plastic">
                    <span class="cat-emoji">🥡</span>
                    <span class="cat-name">{{ ui.types.plastic }}</span>
                </button>
                <button class="cat-btn" onclick="filterCat('oversized')" data-cat="oversized">
                    <span class="cat-emoji">🛋️</span>
                    <span class="cat-name">{{ ui.types.oversized }}</span>
                </button>
                <button class="cat-btn" onclick="filterCat('hazardous')" data-cat="hazardous">
                    <span class="cat-emoji">🔋</span>
                    <span class="cat-name">{{ ui.types.hazardous }}</span>
                </button>
            </div>
        </div>
    </div>

    <!-- 📸 相机模态框 -->
    <div id="cameraModal" class="modal">
        <div class="modal-content">
            <div class="modal-header">
                <span class="modal-title">{{ ui.camera_title }}</span>
                <button class="close-btn" onclick="closeModal('cameraModal')">&times;</button>
            </div>
            <div class="camera-container">
                <p>{{ ui.camera_tip }}</p>
                <div class="camera-preview">
                    <input type="file" id="cameraInput" class="camera-input" accept="image/*" capture="camera" onchange="previewImage(this)">
                    <div class="camera-placeholder" id="cameraPlaceholder">
                        📷 {{ ui.take_photo }}
                    </div>
                    <img id="previewImg" class="preview-image" style="display:none;">
                </div>
                <button id="analyzeBtn" class="analyze-btn" onclick="analyzeImage()" style="display:none;">
                    🔍 {{ ui.analyzing }}
                </button>
                <div id="recognitionResults" class="recognition-results"></div>
            </div>
        </div>
    </div>

    <!-- 🔔 设置模态框 -->
    <div id="settingsModal" class="modal">
        <div class="modal-content">
            <div class="modal-header">
                <span class="modal-title">{{ ui.notification_title }}</span>
                <button class="close-btn" onclick="closeModal('settingsModal')">&times;</button>
            </div>
            <div class="settings-group">
                <label class="settings-label">
                    <input type="checkbox" id="enableNotifications" class="settings-checkbox">
                    {{ ui.enable_notifications }}
                </label>
            </div>
            <div class="settings-group">
                <label class="settings-label">{{ ui.reminder_time }}</label>
                <input type="time" id="reminderTime" class="settings-time" value="19:00">
            </div>
            <button class="save-btn" onclick="saveSettings()">{{ ui.save_settings }}</button>
        </div>
    </div>

    <script>
        const LANG = "{{ lang }}";
        const DAYS = {{ ui.days | tojson }};
        const TODAY_IDX = {{ today_idx }};
        const searchInput = document.getElementById('searchInput');
        const resultsContainer = document.getElementById('live-results');
        const categoryNav = document.getElementById('category-nav');

        function renderCalendar(schedule) {
            const grid = document.getElementById('weekGrid');
            grid.innerHTML = '';
            for (let i = 0; i < 7; i++) {
                let pyDay = (i + 6) % 7;
                let icon = '<span class="day-icon" style="opacity:0.1; filter:grayscale(1);">・</span>';
                if (schedule.burnable.includes(pyDay)) icon = '<span class="day-icon type-burnable">🔥</span>';
                else if (schedule.resource.includes(pyDay)) icon = '<span class="day-icon type-resource">🧴</span>';
                else if (schedule.non_burnable.includes(pyDay)) icon = '<span class="day-icon type-non_burnable">🧱</span>';

                const isToday = (i === TODAY_IDX); 
                grid.innerHTML += `<div class="day-col ${isToday?'today':''}">
                    <span class="day-name">${DAYS[i]}</span>${icon}</div>`;
            }
        }

        async function fetchSchedule(wardId) {
            try {
                const res = await fetch(`/api/schedule?ward=${wardId}`);
                const data = await res.json();
                renderCalendar(data);
                document.getElementById('currentWardName').innerText = wardId;
            } catch(e) { console.error(e); }
        }

        document.getElementById('wardSelect').addEventListener('change', (e) => fetchSchedule(e.target.value));
        fetchSchedule(document.getElementById('wardSelect').value);

        async function queryData(params) {
            const res = await fetch(`/api/search?lang=${LANG}&${params}`);
            const data = await res.json();
            
            resultsContainer.innerHTML = '';
            
            if (data.length > 0) {
                categoryNav.style.display = 'none';
                data.forEach(item => {
                    resultsContainer.innerHTML += `
                        <div class="result-card cat-${item.category_key}">
                            <div>
                                <div class="item-name">${item.keyword}</div>
                                <div class="item-tip">${item.tips}</div>
                            </div>
                            <span class="cat-badge">${item.category_text}</span>
                        </div>
                    `;
                });
                
                if (params.includes('category=')) {
                     resultsContainer.innerHTML += `
                        <div style="text-align:center; margin-top:20px;">
                            <button onclick="clearSearch()" style="background:#5BCBBB; border:none; color:white; padding:10px 25px; border-radius:30px; font-weight:bold; cursor:pointer; box-shadow:0 4px 10px rgba(91, 203, 187, 0.4);">
                                🔙 Back
                            </button>
                        </div>
                    `;
                }

            } else {
                if (params.includes('q=')) {
                    categoryNav.style.display = 'none';
                    resultsContainer.innerHTML = `<div class="empty-state">🤔 {{ ui.no_result_tip }}</div>`;
                }
            }
        }

        function filterCat(catKey) {
            queryData(`category=${catKey}`);
            searchInput.value = '';
        }
        
        function clearSearch() {
            resultsContainer.innerHTML = '';
            categoryNav.style.display = 'block';
            searchInput.value = '';
        }

        let debounceTimeout;
        searchInput.addEventListener('input', (e) => {
            clearTimeout(debounceTimeout);
            const val = e.target.value.trim();
            if (!val) { clearSearch(); return; }
            debounceTimeout = setTimeout(() => { queryData(`q=${encodeURIComponent(val)}`); }, 300);
        });

        // 📸 相机功能
        function openCamera() {
            document.getElementById('cameraModal').style.display = 'block';
        }

        function openSettings() {
            document.getElementById('settingsModal').style.display = 'block';
            loadSettings();
        }

        function closeModal(modalId) {
            document.getElementById(modalId).style.display = 'none';
            resetCamera();
        }

        function previewImage(input) {
            const file = input.files[0];
            if (file) {
                const reader = new FileReader();
                reader.onload = function(e) {
                    document.getElementById('previewImg').src = e.target.result;
                    document.getElementById('previewImg').style.display = 'block';
                    document.getElementById('cameraPlaceholder').style.display = 'none';
                    document.getElementById('analyzeBtn').style.display = 'block';
                };
                reader.readAsDataURL(file);
            }
        }

        function resetCamera() {
            document.getElementById('cameraInput').value = '';
            document.getElementById('previewImg').style.display = 'none';
            document.getElementById('cameraPlaceholder').style.display = 'block';
            document.getElementById('analyzeBtn').style.display = 'none';
            document.getElementById('recognitionResults').innerHTML = '';
        }

        async function analyzeImage() {
            const btn = document.getElementById('analyzeBtn');
            btn.disabled = true;
            btn.textContent = '{{ ui.analyzing }}';
            
            const fileInput = document.getElementById('cameraInput');
            const file = fileInput.files[0];
            
            if (file) {
                const formData = new FormData();
                formData.append('image', file);
                formData.append('lang', LANG);
                
                try {
                    const res = await fetch('/api/recognize', {
                        method: 'POST',
                        body: formData
                    });
                    const data = await res.json();
                    displayRecognitionResults(data);
                } catch (e) {
                    console.error('Recognition failed:', e);
                }
            }
            
            btn.disabled = false;
            btn.textContent = '🔍 Analyze';
        }

        function displayRecognitionResults(results) {
            const container = document.getElementById('recognitionResults');
            container.innerHTML = '';
            
            if (results && results.length > 0) {
                results.forEach(result => {
                    container.innerHTML += `
                        <div class="recognition-item">
                            <div class="item-name">${result.keyword}</div>
                            <div class="item-tip">${result.tips}</div>
                            <div class="confidence">置信度: ${(result.confidence * 100).toFixed(1)}%</div>
                            <span class="cat-badge" style="background: var(--col-${result.category_key}); color: white; margin-top: 8px; display: inline-block;">
                                ${result.category_text}
                            </span>
                        </div>
                    `;
                });
            } else {
                container.innerHTML = '<div class="empty-state">无法识别，请尝试更清晰的照片</div>';
            }
        }

        // 🔔 通知功能
        function loadSettings() {
            const enabled = localStorage.getItem('notificationsEnabled') === 'true';
            const time = localStorage.getItem('reminderTime') || '19:00';
            
            document.getElementById('enableNotifications').checked = enabled;
            document.getElementById('reminderTime').value = time;
        }

        function saveSettings() {
            const enabled = document.getElementById('enableNotifications').checked;
            const time = document.getElementById('reminderTime').value;
            
            localStorage.setItem('notificationsEnabled', enabled);
            localStorage.setItem('reminderTime', time);
            
            if (enabled && 'Notification' in window) {
                if (Notification.permission === 'default') {
                    Notification.requestPermission();
                }
                setupNotificationSchedule();
            }
            
            closeModal('settingsModal');
            alert('设置已保存!');
        }

        function setupNotificationSchedule() {
            // 基于用户设置的时间和区域，计算下次垃圾收集的提醒
            const wardId = document.getElementById('wardSelect').value;
            const reminderTime = localStorage.getItem('reminderTime') || '19:00';
            
            // 这里可以添加更复杂的逻辑来安排通知
            console.log('Setting up notifications for', wardId, 'at', reminderTime);
        }

        // 初始化通知检查
        if (localStorage.getItem('notificationsEnabled') === 'true') {
            setupNotificationSchedule();
        }
    </script>
</body>
</html>

"""

# ================= DB (MySQL / Memory Fallback) =================

def get_db():
    """
    尝试连接数据库。
    1. 优先尝试本地 MAMP MySQL
    2. 如果失败（例如在 Vercel 上），返回 None，触发内存模式
    """
    if 'db' not in g:
        try:
            # 设置连接超时为 1 秒，避免在无 DB 环境下卡顿
            g.db = pymysql.connect(connect_timeout=1, **MYSQL_CONFIG)
        except Exception:
            g.db = None
    return g.db

@app.teardown_appcontext
def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        try:
            db.close()
        except:
            pass

def init_db():
    # 本地开发用，Vercel 上跳过
    try:
        conn = pymysql.connect(connect_timeout=1, **MYSQL_CONFIG)
        with conn.cursor() as cursor:
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {MYSQL_CONFIG['db']} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
            cursor.execute(f"USE {MYSQL_CONFIG['db']}")
            sql = """
            CREATE TABLE IF NOT EXISTS waste_multi (
                id INT AUTO_INCREMENT PRIMARY KEY,
                keyword_json TEXT,
                search_term TEXT,
                category_key VARCHAR(50),
                tips_json TEXT
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
            cursor.execute(sql)
        conn.commit()
        conn.close()
    except:
        pass # Vercel 环境下无视错误

def init_data():
    # 本地开发用
    try:
        conn = pymysql.connect(connect_timeout=1, **MYSQL_CONFIG)
        with conn.cursor() as cursor:
            cursor.execute(f"USE {MYSQL_CONFIG['db']}")
            cursor.execute("SELECT count(*) as cnt FROM waste_multi")
            if cursor.fetchone()['cnt'] == 0:
                print("Importing data to MySQL...")
                sql = "INSERT INTO waste_multi (keyword_json, search_term, category_key, tips_json) VALUES (%s, %s, %s, %s)"
                data_tuples = [(json.dumps(x['keyword']), x['search_term'], x['category_key'], json.dumps(x['tips'])) for x in INITIAL_DATA]
                cursor.executemany(sql, data_tuples)
                conn.commit()
        conn.close()
    except:
        pass

# ================= Routes =================
@app.route('/')
def index():
    lang = request.args.get('lang', 'ja')
    if lang not in ['ja', 'en', 'zh']: lang = 'ja'
    today_idx = (datetime.datetime.today().weekday() + 1) % 7
    return render_template_string(HTML_TEMPLATE, lang=lang, ui=UI_TEXT[lang], today_idx=today_idx, wards=TOKYO_WARDS)

@app.route('/api/search')
def api_search():
    lang = request.args.get('lang', 'ja')
    q = request.args.get('q', '').strip().lower()
    cat = request.args.get('category', '').strip()
    
    conn = get_db()
    
    # -------------------------------------------------
    # 模式 A: 数据库模式 (本地 MAMP)
    # -------------------------------------------------
    if conn:
        try:
            with conn.cursor() as cursor:
                if q:
                    sql = "SELECT * FROM waste_multi WHERE search_term LIKE %s LIMIT 50"
                    cursor.execute(sql, (f'%{q}%',))
                elif cat:
                    sql = "SELECT * FROM waste_multi WHERE category_key = %s LIMIT 50"
                    cursor.execute(sql, (cat,))
                else:
                    return jsonify([])
                rows = cursor.fetchall()
            
            # 格式化输出
            results = []
            for row in rows:
                kw_map = json.loads(row['keyword_json'])
                tips_map = json.loads(row['tips_json'])
                cat_key = row['category_key']
                results.append({
                    'keyword': kw_map.get(lang, kw_map.get('ja')),
                    'tips': tips_map.get(lang, tips_map.get('ja')),
                    'category_key': cat_key,
                    'category_text': UI_TEXT[lang]['types'].get(cat_key, cat_key)
                })
            return jsonify(results)
        except:
            pass # 如果中途失败，跌落到内存模式

    # -------------------------------------------------
    # 模式 B: 内存模式 (Vercel / 无数据库)
    # 直接搜索 INITIAL_DATA 列表
    # -------------------------------------------------
    results = []
    
    if not q and not cat:
        return jsonify([])

    for item in INITIAL_DATA:
        matched = False
        # 搜索逻辑
        if q:
            # 简单的包含匹配
            if q in item['search_term'].lower():
                matched = True
        # 分类逻辑
        elif cat:
            if item['category_key'] == cat:
                matched = True
        
        if matched:
            results.append({
                'keyword': item['keyword'].get(lang, item['keyword'].get('ja')),
                'tips': item['tips'].get(lang, item['tips'].get('ja')),
                'category_key': item['category_key'],
                'category_text': UI_TEXT[lang]['types'].get(item['category_key'], item['category_key'])
            })
            
    return jsonify(results)

@app.route('/api/schedule')
def api_schedule():
    ward = request.args.get('ward', 'default')
    return jsonify(WARD_RULES_MOCK.get(ward, WARD_RULES_MOCK['default']))

@app.route('/api/recognize', methods=['POST'])
def api_recognize():
    """
    AI图像识别API
    模拟图像识别功能，实际应用中可以集成Google Vision API、百度AI等
    """
    lang = request.form.get('lang', 'ja')
    
    # 检查是否有上传的图片
    if 'image' not in request.files:
        return jsonify([])
    
    file = request.files['image']
    if file.filename == '':
        return jsonify([])
    
    # 模拟AI识别过程
    # 在真实应用中，这里会调用AI识别API
    recognition_results = simulate_image_recognition()
    
    # 格式化返回结果
    formatted_results = []
    for result in recognition_results:
        item_data = next((item for item in INITIAL_DATA if item['category_key'] == result['category']), None)
        if item_data:
            formatted_results.append({
                'keyword': item_data['keyword'].get(lang, item_data['keyword'].get('ja')),
                'tips': item_data['tips'].get(lang, item_data['tips'].get('ja')),
                'category_key': result['category'],
                'category_text': UI_TEXT[lang]['types'].get(result['category'], result['category']),
                'confidence': result['confidence']
            })
    
    return jsonify(formatted_results)

def simulate_image_recognition():
    """
    模拟AI图像识别
    在实际应用中，这里应该调用真实的AI识别API
    """
    # 模拟可能的识别结果
    possible_results = [
        {'category': 'burnable', 'confidence': 0.85},
        {'category': 'resource', 'confidence': 0.75},
        {'category': 'non_burnable', 'confidence': 0.65},
        {'category': 'plastic', 'confidence': 0.80},
        {'category': 'hazardous', 'confidence': 0.70}
    ]
    
    # 随机选择1-3个结果，按置信度排序
    num_results = random.randint(1, 3)
    selected_results = random.sample(possible_results, num_results)
    selected_results.sort(key=lambda x: x['confidence'], reverse=True)
    
    return selected_results

if __name__ == '__main__':
    # 尝试初始化本地 DB，失败也没关系
    init_db()
    init_data()

    print(f"Server: http://127.0.0.1:{PORT}")
    app.run(debug=True, port=PORT)
