#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Calibre插件：使用Waifu2x进行图片超分辨率处理
"""

from calibre.customize import EditBookToolPlugin

class Waifu2xSuperResolutionPlugin(EditBookToolPlugin):
    
    name = 'Waifu2x Super Resolution'
    version = (1, 0, 3)
    author = 'Waifu2x Plugin Developer'
    supported_platforms = ['windows', 'osx', 'linux']
    description = '在编辑书籍时使用Waifu2x对图片进行超分辨率处理'
    minimum_calibre_version = (5, 0, 0)
    
    def is_customizable(self):
        return True
    
    def config_widget(self):
        from calibre_plugins.waifu2x_super_resolution.config import ConfigWidget
        return ConfigWidget()
    
    def save_settings(self, config_widget):
        config_widget.save_settings()

