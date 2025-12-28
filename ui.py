#!/usr/bin/env python
# -*- coding: utf-8 -*-

from PyQt5.Qt import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                      QListWidget, QGroupBox, QComboBox, QCheckBox, QFormLayout,
                      QSpinBox, QSplitter, Qt, QSize, QPixmap, QAbstractItemView)
from calibre.gui2 import error_dialog
from calibre_plugins.waifu2x_super_resolution.config import prefs
from io import BytesIO

class SuperResolutionDialog(QDialog):
    
    def __init__(self, parent, image_names, container, boss):
        QDialog.__init__(self, parent)
        self.image_names = image_names
        self.container = container
        self.boss = boss
        
        self.setWindowTitle('图片超分辨率处理')
        self.resize(800, 600)
        
        self.setup_ui()
        self.load_images()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # 主分割器
        splitter = QSplitter(Qt.Horizontal)
        
        # 左侧：图片列表
        left_widget = self.create_image_list_widget()
        splitter.addWidget(left_widget)
        
        # 右侧：设置和预览
        right_widget = self.create_settings_widget()
        splitter.addWidget(right_widget)
        
        splitter.setStretchFactor(0, 2)
        splitter.setStretchFactor(1, 1)
        
        layout.addWidget(splitter)
        
        # 底部按钮
        button_layout = QHBoxLayout()
        
        self.select_all_btn = QPushButton('全选')
        self.select_all_btn.clicked.connect(self.select_all_images)
        button_layout.addWidget(self.select_all_btn)
        
        self.deselect_all_btn = QPushButton('取消全选')
        self.deselect_all_btn.clicked.connect(self.deselect_all_images)
        button_layout.addWidget(self.deselect_all_btn)
        
        button_layout.addStretch()
        
        self.cancel_btn = QPushButton('取消')
        self.cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_btn)
        
        self.process_btn = QPushButton('开始处理')
        self.process_btn.clicked.connect(self.accept)
        self.process_btn.setDefault(True)
        button_layout.addWidget(self.process_btn)
        
        layout.addLayout(button_layout)
    
    def create_image_list_widget(self):
        """创建图片列表部件"""
        group = QGroupBox('图片列表')
        layout = QVBoxLayout()
        
        # 统计标签
        self.stats_label = QLabel()
        layout.addWidget(self.stats_label)
        
        # 图片列表
        self.image_list = QListWidget()
        self.image_list.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.image_list.itemSelectionChanged.connect(self.on_selection_changed)
        layout.addWidget(self.image_list)
        
        group.setLayout(layout)
        return group
    
    def create_settings_widget(self):
        """创建设置部件"""
        group = QGroupBox('处理设置')
        layout = QVBoxLayout()
        
        form = QFormLayout()
        
        # 降噪等级
        self.noise_level = QComboBox()
        self.noise_level.addItems(['0 (无)', '1 (低)', '2 (中)', '3 (高)'])
        self.noise_level.setCurrentIndex(prefs['noise_level'])
        form.addRow('降噪等级:', self.noise_level)
        
        # 放大倍数
        self.scale_factor = QComboBox()
        self.scale_factor.addItems(['1倍 (不放大)', '2倍', '4倍'])
        scale_map = {1: 0, 2: 1, 4: 2}
        self.scale_factor.setCurrentIndex(scale_map.get(prefs['scale_factor'], 1))
        form.addRow('放大倍数:', self.scale_factor)
        
        # 模型类型
        self.model_type = QComboBox()
        self.model_type.addItems([
            'anime_style_art_rgb (动漫)',
            'photo (照片)',
            'anime_style_art (灰度)',
        ])
        models = ['anime_style_art_rgb', 'photo', 'anime_style_art']
        try:
            idx = models.index(prefs['model_type'])
            self.model_type.setCurrentIndex(idx)
        except:
            self.model_type.setCurrentIndex(0)
        form.addRow('模型类型:', self.model_type)
        
        layout.addLayout(form)
        
        # GPU设置
        self.use_gpu = QCheckBox('使用GPU加速')
        self.use_gpu.setChecked(prefs['use_gpu'])
        layout.addWidget(self.use_gpu)
        
        gpu_layout = QHBoxLayout()
        gpu_layout.addWidget(QLabel('GPU ID:'))
        self.gpu_id = QSpinBox()
        self.gpu_id.setMinimum(0)
        self.gpu_id.setMaximum(8)
        self.gpu_id.setValue(prefs['gpu_id'])
        gpu_layout.addWidget(self.gpu_id)
        gpu_layout.addStretch()
        layout.addLayout(gpu_layout)
        
        # TTA模式
        self.tta_mode = QCheckBox('TTA模式 (更高质量，更慢)')
        self.tta_mode.setChecked(prefs['tta_mode'])
        layout.addWidget(self.tta_mode)
        
        # 备份原图
        self.backup_original = QCheckBox('备份原始图片')
        self.backup_original.setChecked(prefs['backup_original'])
        layout.addWidget(self.backup_original)
        
        layout.addStretch()
        
        # 预览区域
        preview_label = QLabel('预览:')
        layout.addWidget(preview_label)
        
        self.preview_image = QLabel()
        self.preview_image.setMinimumSize(QSize(200, 200))
        self.preview_image.setScaledContents(False)
        self.preview_image.setAlignment(Qt.AlignCenter)
        self.preview_image.setStyleSheet('QLabel { background-color: #f0f0f0; border: 1px solid #ccc; }')
        layout.addWidget(self.preview_image)
        
        self.preview_info = QLabel()
        self.preview_info.setWordWrap(True)
        layout.addWidget(self.preview_info)
        
        group.setLayout(layout)
        return group
    
    def load_images(self):
        """加载图片列表"""
        for name in self.image_names:
            self.image_list.addItem(name)
        
        # 默认选中所有图片
        self.image_list.selectAll()
        
        self.update_stats()
    
    def on_selection_changed(self):
        """选择改变时"""
        self.update_stats()
        self.update_preview()
    
    def update_stats(self):
        """更新统计信息"""
        total = len(self.image_names)
        selected = len(self.image_list.selectedItems())
        self.stats_label.setText(f'总共 {total} 张图片，已选择 {selected} 张')
    
    def update_preview(self):
        """更新预览"""
        items = self.image_list.selectedItems()
        if not items:
            self.preview_image.clear()
            self.preview_info.setText('')
            return
        
        # 显示第一张选中的图片
        image_name = items[0].text()
        
        try:
            # 读取图片数据
            image_data = self.container.raw_data(image_name, decode=False)
            
            # 创建QPixmap
            pixmap = QPixmap()
            pixmap.loadFromData(image_data)
            
            if not pixmap.isNull():
                # 缩放到预览区域大小
                scaled_pixmap = pixmap.scaled(
                    self.preview_image.size(),
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation
                )
                self.preview_image.setPixmap(scaled_pixmap)
                
                # 显示图片信息
                info = f'文件名: {image_name}\n'
                info += f'尺寸: {pixmap.width()} x {pixmap.height()}\n'
                info += f'大小: {len(image_data) / 1024:.1f} KB'
                self.preview_info.setText(info)
            else:
                self.preview_image.setText('无法加载预览')
                self.preview_info.setText('')
                
        except Exception as e:
            self.preview_image.setText('预览失败')
            self.preview_info.setText(str(e))
    
    def select_all_images(self):
        """全选图片"""
        self.image_list.selectAll()
    
    def deselect_all_images(self):
        """取消全选"""
        self.image_list.clearSelection()
    
    def get_selected_images(self):
        """获取选中的图片"""
        return [item.text() for item in self.image_list.selectedItems()]
    
    def get_settings(self):
        """获取处理设置"""
        scale_map = {0: 1, 1: 2, 2: 4}
        models = ['anime_style_art_rgb', 'photo', 'anime_style_art']
        
        return {
            'noise_level': self.noise_level.currentIndex(),
            'scale_factor': scale_map[self.scale_factor.currentIndex()],
            'model_type': models[self.model_type.currentIndex()],
            'use_gpu': self.use_gpu.isChecked(),
            'gpu_id': self.gpu_id.value(),
            'tta_mode': self.tta_mode.isChecked(),
            'backup_original': self.backup_original.isChecked(),
        }

