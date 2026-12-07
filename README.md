# 简易人脸识别系统

Django 5.2 + face_recognition + MySQL 8 实现的简易人脸识别系统，支持摄像头抓拍识别、人员管理、识别记录查询和统计看板。

## 功能

- **登录/注销**：Django Auth，未登录拦截
- **人脸识别页 /recognize/**：打开摄像头 → 抓拍 → 上传比对 → 展示结果（成功 / 未查询到 / 无脸 / 多张脸 / 人脸过小）
- **人员管理 /persons/**：增删改查 + 摄像头直接拍照录入人脸
- **识别记录 /records/**：每次识别的抓拍图、匹配人员、人脸距离、结果
- **统计看板 /dashboard/**：今日 KPI + 7 天趋势 + 结果分布饼图

## 技术栈

| 组件 | 版本 | 用途 |
|------|------|------|
| Python | 3.12 | 全部代码 |
| Django | 5.2 | Web 框架 |
| MySQL | 8.0 | 业务数据 + 人脸特征（JSON） |
| face_recognition | 1.3.0 | 人脸检测 + 128 维特征提取 |
| dlib-bin | 19.24.6 | face_recognition 的 C++ 底层（预编译轮子） |
| OpenCV | 5.0 | 图像处理 |
| numpy | 2.x | 向量计算 |
| Bootstrap | 5.3.3 | 页面样式 |
| ECharts | 5.5 | 统计图表 |

## 项目结构

```
face/
├── manage.py
├── simpleface/              # 项目配置
│   ├── settings.py          # 含人脸识别阈值
│   └── urls.py
├── faceapp/                 # 业务应用
│   ├── models.py            # Person / FaceFeature / RecognizeLog
│   ├── admin.py
│   ├── urls.py
│   ├── views/               # pages / person / face / record / stats
│   ├── utils/
│   │   ├── response.py      # 统一 JSON 响应
│   │   └── face.py          # 检测、特征提取、1:N 比对
│   ├── templates/           # base / login / recognize / persons / records / dashboard
│   └── static/vendor/       # Bootstrap 5 + ECharts 5
├── scripts/                 # init_data / load_face / verify_match
├── photos/                  # 演示用注册照（自行准备）
├── media/                   # 运行时上传的人脸照与抓拍图
└── requirements.txt
```

## 快速开始

### 1. 安装依赖

```powershell
pip install -r requirements.txt
```

### 2. 创建数据库（MySQL 8）

```sql
CREATE DATABASE simple_face DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

如果数据库账号密码不是 root/123456，设置环境变量：

```powershell
$env:DB_USER = "root"
$env:DB_PASSWORD = "your_password"
```

### 3. 迁移 + 初始化

```powershell
python manage.py migrate
python scripts/init_data.py
```

初始化后有 10 名空壳人员（P001 ~ P010），需要给每个人录入人脸照才能识别。

### 4. 录入人脸

方式一：页面录入（推荐）

登录后进入「人员管理」，点击某人的「📷 录入人脸」，弹窗会自动打开摄像头（预览为镜像显示，方便对准），点击「拍照」确认后点击「确认录入」即可。

方式二：脚本批量录入

准备几张正面照，命名为 `photos/P001.jpg`，然后：

```powershell
python scripts/load_face.py P001 photos/P001.jpg
python scripts/load_face.py P002 photos/P002.jpg
# ... 依次录入
```

### 5. 启动

```powershell
python manage.py runserver 0.0.0.0:8000
```

访问 http://127.0.0.1:8000/ 会自动跳到登录页。

### 6. 默认账号

| 账号 | 密码 | 权限 |
|------|------|------|
| admin | admin123456 | 管理员 |
| demo | demo123456 | 普通演示账号 |

## 阈值调整（settings.py）

| 参数 | 默认 | 含义 |
|------|------|------|
| `FACE_MATCH_THRESHOLD` | 0.40 | 距离 ≤ 此值判定为"识别成功" |
| `FACE_LOW_THRESHOLD` | 0.50 | 0.40 < 距离 ≤ 此值判定为"相似度偏低" |
| `FACE_MIN_SIZE` | 80 | 人脸短边像素，低于此值判定"人脸过小" |
| `FACE_MAX_UPLOAD_MB` | 5 | 单张上传图片最大 MB |

## 1:N 比对原理

```
上传图片 → analyze() → 检测+质量校验+提取 128 维特征 embedding
                      → match(embedding) → FaceFeature 表底库取所有特征
                                        → numpy face_distance 算距离矩阵
                                        → 取 argmin 最小距离
                                        → 按阈值判定 success / low / unmatched
```

## 六类识别结果

| 结果 | 提示 | 处理 |
|------|------|------|
| `success` | 识别成功 | 显示编号姓名部门 + 人脸距离 |
| `low` | 相似度偏低，请调整姿态后重试 | 只显示候选 + 提示重试 |
| `unmatched` | 数据库中未查询到该人员 | 不暴露任何候选身份 |
| `no_face` | 未检测到人脸，请正对摄像头 | — |
| `multi_face` | 检测到多张人脸，请保证画面中只有一人 | — |
| `too_small` | 人脸过小，请靠近摄像头 | — |

## API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/person/list/` | 人员列表（q 搜索，page/size 分页） |
| POST | `/api/person/create/` | 新增人员 |
| GET | `/api/person/<id>/` | 人员详情 |
| POST | `/api/person/<id>/update/` | 更新人员 |
| POST | `/api/person/<id>/delete/` | 删除人员 |
| POST | `/api/face/<id>/register/` | 给人员录入人脸（覆盖旧特征） |
| POST | `/api/face/recognize/` | 上传抓拍图识别 |
| GET | `/api/face/<id>/list/` | 查询人员所有录入人脸 |
| POST | `/api/face/<id>/delete/` | 删除一条录入人脸 |
| GET | `/api/record/list/` | 识别记录列表 |
| GET | `/api/stats/summary/` | 今日 + 7 天统计 |

统一 JSON 格式：`{"status": true/false, "data": ..., "error": "..."}`
