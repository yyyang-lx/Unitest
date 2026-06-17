# Unitest 项目开发及使用心得

## 一、项目概述

Unitest 是一个图像分割测试平台，主要用于测试和验证阿里云图像分割API的效果。项目包含前端Vue应用和后端FastAPI服务，支持多种分割模式、批量测试和流水线处理功能。

## 二、开发历程

### 2.1 功能迭代

#### 阶段一：基础功能改造

**问题描述**：原始的"肤色分割"功能实际实现的是通用分割，存在命名不符问题。

**解决方案**：
- 将前端"肤色分割"按钮统一改为"通用分割"
- 更新相关文档和配置

**文件修改**：
- `frontend/src/views/Compare.vue`
- `frontend/src/views/Pipeline.vue`
- `frontend/src/views/Batch.vue`

---

#### 阶段二：功能替换

**问题描述**："人体分割"功能无法正常识别人脸，而"通用分割"可以实现人体与背景分割，功能存在冗余。

**解决方案**：
- 将"人体分割"改为"服饰分割"
- 接入阿里云服饰分割API (`SegmentClothAdvanceRequest`)
- 修复响应解析逻辑（服饰分割返回 `Data.Elements[].ImageURL` 格式）

**技术难点**：
```python
# 服饰分割API响应格式与其他API不同
def segment_cloth(self, image_bytes):
    request = SegmentClothAdvanceRequest()
    request.image_url_object = image_bytes
    response = self.client.segment_cloth_advance(request)
    
    # 解析响应（支持多种格式）
    data = response.data
    if hasattr(data, 'to_map'):
        data = data.to_map()
    
    # 提取ImageURL
    elements = data.get('Elements', [])
    for element in elements:
        image_url = element.get('ImageURL')
        if image_url and image_url != 'None':
            return self._download_image(image_url)
    return None
```

**文件修改**：
- `backend/engines/aliyun.py`
- `backend/test_segment.py`

---

#### 阶段三：批量测试功能完善

**问题描述**：批量测试显示假数据，测试次数设置为3却显示10次结果，且无结果预览。

**解决方案**：
- 修复后端接口参数接收方式（`Query` → `Form`）
- 修复断言引擎测试次数问题（默认使用用户设置的次数而非固定10次）
- 添加图片预览区域

**关键修复**：
```python
# main.py - 修复断言调用
assertions = assertion_engine.run_all_assertions(
    status_code=code,
    response_time=response_time,
    image_base64=result_base64,
    success_count=1,
    ai_score=ai_result['score'],
    total_count=1  # 传入实际测试次数
)
```

---

#### 阶段四：流水线功能扩展

**需求描述**：用户希望扩展流水线功能，支持多种图像处理步骤。

**实现内容**：

| 步骤类型 | 功能描述 | 参数配置 |
|---------|---------|---------|
| 服饰分割 | 服饰区域分割 | 无 |
| 通用分割 | 通用图像分割 | 无 |
| 图片缩放 | 调整图片尺寸 | 宽度、高度 |
| 模糊处理 | 高斯模糊 | 模糊半径(1-20) |
| 灰度转换 | 转为灰度图 | 无 |
| 图片翻转 | 水平/垂直翻转 | 翻转方向 |
| 亮度调整 | 调整亮度 | 亮度因子(0-3) |
| 对比度调整 | 调整对比度 | 对比度因子(0-3) |

**交互优化**：
- 步骤库卡片美化（渐变背景、悬停动画、发光效果）
- 参数配置面板（点击展开/收起）
- 修复事件冒泡问题

**文件修改**：
- `frontend/src/views/Pipeline.vue`
- `backend/engines/pipeline.py`
- `backend/main.py`

---

#### 阶段五：AI评分功能启用

**需求描述**：启用AI评分功能，对分割结果进行质量评估。

**解决方案**：
- 修改 `ai_score.py`，启用API密钥读取
- 配置环境变量 `AI_API_KEY`
- 集成到分割流程中

**代码修改**：
```python
# ai_score.py - 启用AI评分
def __init__(self):
    self.api_key = os.getenv("AI_API_KEY")
    self.model = os.getenv("AI_MODEL", "qwen3-vl-plus")
```

---

### 2.2 技术难点与解决方案

#### 问题1：API响应格式不一致

**现象**：不同分割API返回的数据结构不同，导致解析失败。

**解决方案**：
- 设计灵活的响应解析逻辑
- 支持对象、字典、字符串多种格式
- 大小写不敏感的键名匹配

#### 问题2：事件冒泡导致参数配置面板关闭

**现象**：点击输入框的上下箭头时，触发父元素点击事件，导致参数面板关闭。

**解决方案**：
```vue
<!-- 添加事件阻止冒泡 -->
<div @click.stop>
    <input type="number" v-model="param.width" />
</div>
```

#### 问题3：批量测试断言显示错误

**现象**：单次调用显示成功率为1/10，而非1/1。

**解决方案**：
- 在断言调用时传入 `total_count` 参数
- 确保断言引擎使用实际测试次数计算成功率

---

## 三、使用指南

### 3.1 环境配置

1. **安装依赖**：
```bash
# 后端
cd backend
pip install -r requirements.txt

# 前端
cd frontend
npm install
```

2. **配置环境变量**：
```bash
# 复制示例配置
cd backend
copy .env.example .env

# 编辑.env文件，填入你的密钥
ALIYUN_AK_ID=你的阿里云AccessKeyId
ALIYUN_AK_SECRET=你的阿里云AccessKeySecret
AI_API_KEY=你的通义千问VL APIKey
```

3. **启动服务**：
```bash
# 后端（端口8000）
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000

# 前端（端口5173）
cd frontend
npm run dev
```

### 3.2 功能使用

#### 对比功能
1. 上传图片
2. 选择分割类型（服饰分割/通用分割）
3. 点击"开始分割"
4. 查看原图与分割结果对比
5. 查看五维度断言结果

#### 批量测试
1. 上传图片
2. 设置测试次数
3. 选择分割类型
4. 点击"开始批量测试"
5. 查看成功率、平均响应时间等统计数据

#### 流水线功能
1. 上传图片（运行流水线页面）
2. 从步骤库添加步骤到流水线
3. 点击步骤卡片配置参数
4. 点击"运行流水线"
5. 查看每步骤的处理结果

---

## 四、项目结构
```tree
Unitest/
├── frontend/                  # 前端Vue应用
│   ├── src/
│   │   ├── views/
│   │   │   ├── Compare.vue    # 对比页面
│   │   │   ├── Batch.vue      # 批量测试页面
│   │   │   └── Pipeline.vue   # 流水线页面
│   │   ├── components/        # 公共组件
│   │   ├── App.vue            # 根组件
│   │   └── main.js            # 入口文件
│   ├── package.json
│   └── vite.config.js
├── backend/                   # 后端FastAPI服务
│   ├── engines/               # 引擎模块
│   │   ├── aliyun.py          # 阿里云SDK封装
│   │   ├── ai_score.py        # AI评分模块
│   │   └── pipeline.py        # 流水线引擎
│   ├── main.py                # 主入口
│   ├── requirements.txt
│   └── .env                   # 环境变量（不提交）
├── .gitignore                 # Git忽略配置
└── .env.example               # 环境变量示例
```
---

## 五、开发心得

### 5.1 架构设计
- **前后端分离**：前端Vue + 后端FastAPI，通过REST API通信
- **模块化设计**：将分割引擎、AI评分、流水线等功能独立为模块
- **配置化管理**：敏感信息通过环境变量管理，不硬编码

### 5.2 最佳实践
1. **环境变量隔离**：敏感配置放在 `.env` 文件，通过 `.gitignore` 排除
2. **API响应兼容**：处理第三方API时考虑多种响应格式
3. **事件处理规范**：注意事件冒泡问题，合理使用 `@click.stop`
4. **代码复用**：流水线步骤设计为可扩展的插件式架构

### 5.3 待改进项
1. **性能优化**：批量测试时添加进度条显示
2. **错误处理**：完善异常捕获和用户友好提示
3. **文档完善**：补充API文档和使用手册
4. **测试覆盖**：增加单元测试和集成测试

---

## 六、总结

通过本次开发，完成了以下核心功能：

1. ✅ 图像分割类型改造（肤色分割→通用分割，人体分割→服饰分割）
2. ✅ 服饰分割API接入与响应解析
3. ✅ 批量测试功能完善（真实数据、结果预览）
4. ✅ 流水线功能扩展（8种步骤类型）
5. ✅ UI美化（按钮样式、动画效果）
6. ✅ AI评分功能集成
7. ✅ 代码安全（敏感信息处理）
