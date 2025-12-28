#!/usr/bin/env python
# -*- coding: utf-8 -*-

from PyQt5.Qt import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                      QLineEdit, QPushButton, QComboBox, QSpinBox,
                      QCheckBox, QGroupBox, QFileDialog, QFormLayout)
from calibre.utils.config import JSONConfig

# 插件配置
prefs = JSONConfig('plugins/waifu2x_super_resolution')

# 默认配置
prefs.defaults['waifu2x_path'] = ''
prefs.defaults['noise_level'] = 1
prefs.defaults['scale_factor'] = 2
prefs.defaults['model_type'] = 'anime_style_art_rgb'
prefs.defaults['use_gpu'] = True
prefs.defaults['gpu_id'] = 0
prefs.defaults['tta_mode'] = False
prefs.defaults['backup_original'] = True

class ConfigWidget(QWidget):
    
    def __init__(self):
        QWidget.__init__(self)
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)
        
        # Waifu2x路径设置
        path_group = QGroupBox('Waifu2x设置')
        path_layout = QVBoxLayout()
        
        path_form = QFormLayout()
        self.waifu2x_path = QLineEdit(self)
        self.waifu2x_path.setText(prefs['waifu2x_path'])
        path_btn = QPushButton('浏览...')
        path_btn.clicked.connect(self.select_waifu2x_path)
        
        path_h_layout = QHBoxLayout()
        path_h_layout.addWidget(self.waifu2x_path)
        path_h_layout.addWidget(path_btn)
        path_form.addRow('Waifu2x执行文件:', path_h_layout)
        
        path_layout.addLayout(path_form)
        path_group.setLayout(path_layout)
        self.layout.addWidget(path_group)
        
        # 处理参数设置
        param_group = QGroupBox('默认处理参数')
        param_layout = QFormLayout()
        
        # 降噪等级
        self.noise_level = QComboBox(self)
        self.noise_level.addItems(['0 (无)', '1 (低)', '2 (中)', '3 (高)'])
        self.noise_level.setCurrentIndex(prefs['noise_level'])
        param_layout.addRow('降噪等级:', self.noise_level)
        
        # 放大倍数
        self.scale_factor = QComboBox(self)
        self.scale_factor.addItems(['1 (不放大)', '2倍', '4倍'])
        scale_map = {1: 0, 2: 1, 4: 2}
        self.scale_factor.setCurrentIndex(scale_map.get(prefs['scale_factor'], 1))
        param_layout.addRow('放大倍数:', self.scale_factor)
        
        # 模型类型
        self.model_type = QComboBox(self)
        self.model_type.addItems([
            'anime_style_art_rgb (动漫风格)',
            'photo (照片)',
            'anime_style_art (动漫灰度)',
        ])
        models = ['anime_style_art_rgb', 'photo', 'anime_style_art']
        try:
            idx = models.index(prefs['model_type'])
            self.model_type.setCurrentIndex(idx)
        except ValueError:
            self.model_type.setCurrentIndex(0)
        param_layout.addRow('模型类型:', self.model_type)
        
        param_group.setLayout(param_layout)
        self.layout.addWidget(param_group)
        
        # GPU设置
        gpu_group = QGroupBox('GPU设置')
        gpu_layout = QFormLayout()
        
        self.use_gpu = QCheckBox('使用GPU加速')
        self.use_gpu.setChecked(prefs['use_gpu'])
        gpu_layout.addRow(self.use_gpu)
        
        self.gpu_id = QSpinBox(self)
        self.gpu_id.setMinimum(0)
        self.gpu_id.setMaximum(8)
        self.gpu_id.setValue(prefs['gpu_id'])
        gpu_layout.addRow('GPU ID:', self.gpu_id)
        
        self.tta_mode = QCheckBox('TTA模式 (更高质量，更慢)')
        self.tta_mode.setChecked(prefs['tta_mode'])
        gpu_layout.addRow(self.tta_mode)
        
        gpu_group.setLayout(gpu_layout)
        self.layout.addWidget(gpu_group)
        
        # 其他设置
        other_group = QGroupBox('其他设置')
        other_layout = QVBoxLayout()
        
        self.backup_original = QCheckBox('备份原始图片')
        self.backup_original.setChecked(prefs['backup_original'])
        other_layout.addWidget(self.backup_original)
        
        other_group.setLayout(other_layout)
        self.layout.addWidget(other_group)
        
        # 说明文本
        info_label = QLabel(
            '说明：\n'
            '1. 需要安装waifu2x-ncnn-vulkan或waifu2x-caffe\n'
            '2. 下载地址: https://github.com/nihui/waifu2x-ncnn-vulkan/releases\n'
            '3. 选择对应平台的可执行文件路径'
        )
        info_label.setWordWrap(True)
        self.layout.addWidget(info_label)
        
        self.layout.addStretch()
    
    def select_waifu2x_path(self):
        path = QFileDialog.getOpenFileName(
            self, '选择Waifu2x可执行文件', '', 
            'Executable Files (*.exe);;All Files (*.*)'
        )[0]
        if path:
            self.waifu2x_path.setText(path)
    
    def save_settings(self):
        prefs['waifu2x_path'] = self.waifu2x_path.text()
        prefs['noise_level'] = self.noise_level.currentIndex()
        
        scale_map = {0: 1, 1: 2, 2: 4}
        prefs['scale_factor'] = scale_map[self.scale_factor.currentIndex()]
        
        models = ['anime_style_art_rgb', 'photo', 'anime_style_art']
        prefs['model_type'] = models[self.model_type.currentIndex()]
        
        prefs['use_gpu'] = self.use_gpu.isChecked()
        prefs['gpu_id'] = self.gpu_id.value()
        prefs['tta_mode'] = self.tta_mode.isChecked()
        prefs['backup_original'] = self.backup_original.isChecked()

