#!/usr/bin/env python
# -*- coding: utf-8 -*-

from PyQt5.Qt import QIcon, QAction
from calibre.gui2.tweak_book.plugin import Tool
from calibre.gui2.tweak_book import current_container
from calibre.gui2 import error_dialog, info_dialog
from calibre.utils.resources import get_image_path
from calibre_plugins.waifu2x_super_resolution.image_processor import ImageSuperResolution
from calibre_plugins.waifu2x_super_resolution.ui import SuperResolutionDialog
import os

class Waifu2xTool(Tool):
    
    name = 'waifu2x-tool'
    allowed_in_toolbar = True
    allowed_in_menu = True
    
    def create_action(self, for_toolbar=True):
        icon = get_icons('images/plugin_icon.png')
        ac = QAction(icon, '图片超分辨率', self.gui)
        if not for_toolbar:
            self.register_shortcut(ac, 'waifu2x-super-resolution', default_keys=('Ctrl+Shift+W',))
        ac.triggered.connect(self.process_images)
        return ac
    
    def process_images(self):
        """打开图片超分辨率处理对话框"""
        boss = self.boss
        container = current_container()
        
        if container is None:
            return error_dialog(self.gui, '错误', '请先打开一本书籍', show=True)
        
        # 获取所有图片文件
        image_names = []
        for name in container.name_path_map:
            mt = container.mime_map.get(name, '')
            if mt and mt.startswith('image/'):
                image_names.append(name)
        
        if not image_names:
            return info_dialog(self.gui, '提示', '当前书籍中没有找到图片文件', show=True)
        
        # 显示对话框
        dialog = SuperResolutionDialog(self.gui, image_names, container, boss)
        if dialog.exec_() == dialog.Accepted:
            selected_images = dialog.get_selected_images()
            settings = dialog.get_settings()
            
            if not selected_images:
                return info_dialog(self.gui, '提示', '请至少选择一张图片', show=True)
            
            # 处理图片
            processor = ImageSuperResolution(container, boss)
            processor.process_images(selected_images, settings, self.gui)


def get_icons(name):
    """获取图标"""
    try:
        # 尝试从插件资源加载
        plugin_path = os.path.dirname(os.path.abspath(__file__))
        icon_path = os.path.join(plugin_path, name)
        if os.path.exists(icon_path):
            return QIcon(icon_path)
    except:
        pass
    # 返回默认图标
    return QIcon()

