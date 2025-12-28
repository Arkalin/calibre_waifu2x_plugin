#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
构建Calibre插件ZIP文件的脚本
运行此脚本将自动创建可安装的插件ZIP文件
"""

import os
import zipfile
import shutil
from datetime import datetime

def create_plugin_zip():
    """创建插件ZIP文件"""
    
    # 插件必需文件
    required_files = [
        '__init__.py',
        'main.py',
        'config.py',
        'image_processor.py',
        'ui.py',
        'plugin-import-name-waifu2x_super_resolution.txt',
    ]
    
    # 可选文件
    optional_files = [
        'images/plugin_icon.png',
    ]
    
    # 文档文件（不打包到插件中，但会单独提供）
    doc_files = [
        'README.md',
        '安装说明.txt',
    ]
    
    # 检查必需文件是否存在
    missing_files = []
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print("错误：缺少必需文件：")
        for file in missing_files:
            print(f"  - {file}")
        return False
    
    # 获取版本号
    try:
        with open('version.txt', 'r', encoding='utf-8') as f:
            version = f.read().strip()
    except:
        version = '1.0.0'
    
    # 创建ZIP文件名
    timestamp = datetime.now().strftime('%Y%m%d')
    zip_filename = f'Waifu2x_Super_Resolution_v{version}_{timestamp}.zip'
    
    print(f"正在创建插件文件: {zip_filename}")
    print("-" * 50)
    
    # 创建ZIP文件
    with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        # 添加必需文件
        for file in required_files:
            print(f"添加: {file}")
            zipf.write(file)
        
        # 添加可选文件
        for file in optional_files:
            if os.path.exists(file):
                print(f"添加: {file}")
                zipf.write(file)
            else:
                print(f"跳过: {file} (不存在)")
    
    print("-" * 50)
    print(f"[OK] 插件文件创建成功: {zip_filename}")
    
    # 获取文件大小
    file_size = os.path.getsize(zip_filename)
    print(f"文件大小: {file_size / 1024:.1f} KB")
    
    # 创建发布包（包含文档）
    release_dir = f'Waifu2x_Super_Resolution_v{version}_Release'
    if os.path.exists(release_dir):
        shutil.rmtree(release_dir)
    os.makedirs(release_dir)
    
    # 复制插件ZIP
    shutil.copy(zip_filename, release_dir)
    
    # 复制文档
    for file in doc_files:
        if os.path.exists(file):
            shutil.copy(file, release_dir)
    
    print(f"\n[OK] 发布包创建成功: {release_dir}/")
    print("\n下一步：")
    print("1. 测试插件安装：")
    print(f"   在Calibre中加载 {zip_filename}")
    print("2. 如果测试通过，可以分发整个发布包")
    
    return True

if __name__ == '__main__':
    print("=" * 50)
    print("Calibre插件构建工具")
    print("=" * 50)
    print()
    
    if create_plugin_zip():
        print("\n构建完成！")
    else:
        print("\n构建失败！")

