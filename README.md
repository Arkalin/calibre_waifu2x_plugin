# Waifu2x Super Resolution - Calibre插件

这是一个Calibre编辑器插件，可以在编辑电子书时对图片进行超分辨率处理，使用waifu2x技术提升图片质量。

## 功能特点

- ✨ 在Calibre编辑器中直接处理图片
- 🖼️ 支持批量处理多张图片
- 🎨 支持降噪和放大功能
- 🚀 支持GPU加速
- 💾 可选择备份原始图片
- 🎯 支持多种模型（动漫风格、照片等）

## 安装要求

### 1. 安装Waifu2x

首先需要下载并安装waifu2x可执行程序：

**推荐使用 waifu2x-ncnn-vulkan:**
- 下载地址: https://github.com/nihui/waifu2x-ncnn-vulkan/releases
- 支持Windows、Linux、macOS
- 支持NVIDIA和AMD显卡

**其他选择:**
- waifu2x-caffe (仅Windows): https://github.com/lltcggie/waifu2x-caffe/releases
- waifu2x-converter-cpp: https://github.com/DeadSix27/waifu2x-converter-cpp/releases

### 2. 安装插件

1. 下载本插件的所有文件
2. 将所有文件放在同一个文件夹中
3. 打开Calibre
4. 点击"首选项" → "插件" → "从文件加载插件"
5. 选择包含插件文件的文件夹（或打包成zip文件）
6. 重启Calibre

## 使用方法

### 1. 配置插件

1. 在Calibre中，点击"首选项" → "插件"
2. 找到"Waifu2x Super Resolution"插件
3. 点击"自定义插件"按钮
4. 设置waifu2x可执行文件的路径
5. 配置默认参数（可选）

### 2. 处理图片

1. 在Calibre中打开一本书进行编辑
2. 点击工具栏上的"图片超分辨率"按钮（或使用快捷键 Ctrl+Shift+W）
3. 在弹出的对话框中：
   - 选择要处理的图片
   - 调整处理参数：
     - **降噪等级**: 0-3，数值越高降噪效果越强
     - **放大倍数**: 1x（不放大）、2x、4x
     - **模型类型**: 
       - anime_style_art_rgb: 适合动漫、插画
       - photo: 适合真实照片
       - anime_style_art: 适合灰度图
   - 选择是否使用GPU加速
   - 选择是否备份原始图片
4. 点击"开始处理"

### 3. 处理参数说明

#### 降噪等级
- **0**: 不降噪，仅放大
- **1**: 轻度降噪，适合质量较好的图片
- **2**: 中度降噪，适合一般压缩图片
- **3**: 强力降噪，适合质量很差的图片

#### 放大倍数
- **1x**: 仅降噪，不放大
- **2x**: 放大到2倍分辨率
- **4x**: 放大到4倍分辨率

#### 模型选择
- **anime_style_art_rgb**: 针对动漫风格的彩色图片优化
- **photo**: 针对真实照片优化
- **anime_style_art**: 针对灰度/黑白动漫图片优化

#### GPU设置
- 启用GPU可以显著加快处理速度
- GPU ID通常为0，如有多张显卡可选择其他编号
- TTA模式可以获得更好的质量，但速度会慢一些

## 注意事项

1. **处理时间**: 
   - 使用GPU通常需要几秒到几十秒每张图片
   - 使用CPU可能需要更长时间
   - TTA模式会增加约8倍处理时间

2. **文件大小**:
   - 处理后的图片会以PNG格式保存
   - 文件大小可能会增加
   - 建议处理完后保存书籍前检查文件大小

3. **备份**:
   - 建议首次使用时开启"备份原始图片"选项
   - 备份的图片会保存为 `原文件名.backup`
   - 如果不满意结果，可以从备份恢复

4. **兼容性**:
   - 支持常见的图片格式：JPEG、PNG、BMP、GIF等
   - 输出统一为PNG格式

## 故障排除

### 插件无法启动
- 确保Calibre版本 ≥ 5.0
- 检查插件是否正确安装
- 查看Calibre的调试日志

### 处理失败
- 检查waifu2x可执行文件路径是否正确
- 尝试在命令行手动运行waifu2x确认其工作正常
- 如果使用GPU，确保显卡驱动已更新
- 如果GPU失败，尝试切换到CPU模式

### 处理速度慢
- 启用GPU加速
- 关闭TTA模式
- 减小放大倍数
- 逐张处理而不是批量处理

### 内存不足
- 减小放大倍数
- 减少同时处理的图片数量
- 处理较小尺寸的图片

## 技术细节

### 文件结构
```
waifu2x_super_resolution/
├── __init__.py                 # 插件主入口
├── main.py                     # 编辑器工具集成
├── config.py                   # 配置管理
├── image_processor.py          # 图片处理核心
├── ui.py                       # 用户界面
└── images/
    └── plugin_icon.png         # 插件图标
```

### 依赖
- Calibre ≥ 5.0
- PyQt5 (Calibre自带)
- waifu2x可执行程序

## 开源协议

本插件采用 MIT 协议开源。

## 致谢

- [waifu2x](https://github.com/nagadomi/waifu2x) - 原始waifu2x项目
- [waifu2x-ncnn-vulkan](https://github.com/nihui/waifu2x-ncnn-vulkan) - 高性能实现
- [Calibre](https://calibre-ebook.com/) - 优秀的电子书管理软件

## 问题反馈

如有问题或建议，请提交Issue。

## 相关链接

- Calibre官网: https://calibre-ebook.com/
- waifu2x-ncnn-vulkan: https://github.com/nihui/waifu2x-ncnn-vulkan

