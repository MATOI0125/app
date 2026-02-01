# 🗾 东京垃圾分类助手 | Tokyo Waste Guide

一个智能的垃圾分类指南应用，专门为东京都23区设计，支持多语言（日语、英语、中文）。

A smart waste classification guide app designed for Tokyo's 23 wards, supporting multiple languages (Japanese, English, Chinese).

![Tokyo Waste Guide](https://img.shields.io/badge/Tokyo-Waste%20Guide-brightgreen)
![Languages](https://img.shields.io/badge/Languages-3-blue)
![Flask](https://img.shields.io/badge/Flask-2.0+-red)

## ✨ 功能特色 | Features

### 🔍 核心功能
- **智能搜索**: 100+ 垃圾分类项目，支持中英日三语搜索
- **区域定制**: 东京23区，每个区域有不同的收集规则
- **收集日程**: 可视化展示每周垃圾收集日程
- **分类指南**: 6大垃圾分类类型（可燃、不可燃、资源、有害、大型、塑料）

### 📱 智能功能
- **AI拍照识别**: 拍照自动识别垃圾类型（模拟功能，可集成真实AI API）
- **个性化提醒**: 自定义垃圾收集日提醒
- **离线支持**: 内存模式，无需数据库即可运行

### 🎨 用户体验
- **可爱设计**: 薄荷蓝主题，卡通风格界面
- **响应式**: 完美适配移动设备
- **流畅动画**: 现代化的过渡效果

## 🚀 快速开始

### 环境要求
```
Python 3.7+
Flask 2.0+
```

### 安装运行
```bash
# 克隆项目
git clone [repository-url]
cd tokyo-waste-guide

# 安装依赖
pip install -r requirements.txt

# 运行应用
python app.py
```

访问 `http://127.0.0.1:5001` 即可使用！

## 📊 数据库

### 支持的垃圾分类

#### 🔥 燃やすごみ（可燃垃圾）
厨余垃圾、纸巾、纸尿裤、树枝草叶、口罩、外卖盒等30+项目

#### ♻️ 資源ごみ（资源垃圾）  
PET瓶、易拉罐、玻璃瓶、纸箱、报纸杂志、电子产品等25+项目

#### ☠️ 有害・危険（有害垃圾）
各类电池、过期药品、化学品、节能灯、水银温度计等20+项目

#### 🧱 不燃ごみ（不可燃垃圾）
金属制品、玻璃制品、喷雾罐、打火机等

#### 🛋️ 粗大ごみ（大型垃圾）
家具、自行车、被褥等大件物品

#### 🥡 プラ容器（塑料容器包装）
塑料容器和包装材料

## 🌏 多语言支持

- 🇯🇵 **日语 (Japanese)**: 完整的垃圾分类术语
- 🇬🇧 **英语 (English)**: 面向外国居民
- 🇨🇳 **中文 (Chinese)**: 方便中文用户使用

## 🏗️ 技术架构

### 后端
- **Flask**: 轻量级Web框架
- **PyMySQL**: 数据库连接（支持MySQL）
- **内存模式**: 云部署友好，无需外部数据库

### 前端
- **原生JavaScript**: 无框架依赖
- **响应式CSS**: 移动端优化
- **Web API**: 相机、通知等现代Web功能

### 部署
- **Vercel**: 云端部署配置
- **本地开发**: MAMP MySQL支持

## 📁 项目结构

```
tokyo-waste-guide/
├── app.py              # 主应用文件
├── requirements.txt    # Python依赖
├── vercel.json        # Vercel部署配置
├── .gitignore         # Git忽略规则
└── README.md          # 项目说明
```

## 🔧 API接口

### 搜索API
```
GET /api/search?lang=ja&q=生ごみ
GET /api/search?lang=en&category=burnable
```

### 日程API
```
GET /api/schedule?ward=千代田区
```

### 识别API (拍照功能)
```
POST /api/recognize
Content-Type: multipart/form-data
```

## 🌟 未来计划

- [ ] 集成真实AI图像识别API
- [ ] 推送通知服务
- [ ] 用户收藏和历史记录
- [ ] GPS定位附近回收点
- [ ] 更多日本城市支持
- [ ] PWA离线应用

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

**Made with ❤️ for Tokyo residents**