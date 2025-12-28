#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import subprocess
import tempfile
import shutil
import sys
from PyQt5.Qt import QProgressDialog, Qt
from calibre.gui2 import error_dialog, info_dialog
from calibre_plugins.waifu2x_super_resolution.config import prefs

class ImageSuperResolution:
    
    def __init__(self, container, boss):
        self.container = container
        self.boss = boss
        self.waifu2x_path = prefs['waifu2x_path']
    
    def process_images(self, image_list, settings, parent):
        """处理图片列表"""
        if not self.waifu2x_path or not os.path.exists(self.waifu2x_path):
            return error_dialog(
                parent, '错误', 
                'Waifu2x可执行文件未设置或不存在\n请在插件配置中设置正确的路径',
                show=True
            )
        
        # 创建进度对话框
        progress = QProgressDialog('正在处理图片...', '取消', 0, len(image_list), parent)
        progress.setWindowModality(Qt.WindowModal)
        progress.setWindowTitle('图片超分辨率处理')
        progress.setMinimumDuration(0)
        
        processed_count = 0
        failed_count = 0
        failed_images = []
        modified_files = []  # 记录成功处理的文件
        
        for idx, image_name in enumerate(image_list):
            if progress.wasCanceled():
                break
            
            progress.setLabelText(f'正在处理: {image_name} ({idx + 1}/{len(image_list)})')
            progress.setValue(idx)
            
            try:
                success = self.process_single_image(image_name, settings)
                if success:
                    processed_count += 1
                    modified_files.append(image_name)
                else:
                    failed_count += 1
                    failed_images.append(image_name)
            except Exception as e:
                failed_count += 1
                failed_images.append(f"{image_name}: {str(e)}")
        
        progress.setValue(len(image_list))
        
        # 如果有文件被成功处理，通知编辑器刷新
        if modified_files and self.boss:
            try:
                # 刷新文件浏览器和其他视图
                self.boss.gui.file_list.build()
                # 标记编辑器为已修改状态
                self.boss.set_modified()
            except Exception as e:
                print(f"Warning: Failed to refresh GUI: {str(e)}")
        
        # 显示结果
        msg = f'处理完成!\n\n成功: {processed_count}张\n失败: {failed_count}张'
        if failed_images:
            msg += '\n\n失败的图片:\n' + '\n'.join(failed_images[:10])
            if len(failed_images) > 10:
                msg += f'\n... 还有{len(failed_images) - 10}张'
        
        if processed_count > 0:
            msg += '\n\n提示：请记得保存书籍以应用更改！'
        
        info_dialog(parent, '处理结果', msg, show=True)
    
    def process_single_image(self, image_name, settings):
        """处理单张图片"""
        # 创建临时目录
        temp_dir = tempfile.mkdtemp()
        
        try:
            # 获取原始图片数据
            image_data = self.container.raw_data(image_name, decode=False)
            
            # 备份原始图片（如果设置了）
            if settings.get('backup_original', True):
                backup_name = image_name + '.backup'
                if backup_name not in self.container.name_path_map:
                    # 添加备份文件到容器
                    with self.container.open(backup_name, 'wb') as f:
                        f.write(image_data)
            
            # 保存到临时文件
            input_path = os.path.join(temp_dir, 'input' + os.path.splitext(image_name)[1])
            output_path = os.path.join(temp_dir, 'output.png')
            
            with open(input_path, 'wb') as f:
                f.write(image_data)
            
            # 构建waifu2x命令
            cmd = self.build_waifu2x_command(input_path, output_path, settings)
            
            # 执行waifu2x（隐藏控制台窗口）
            startupinfo = None
            creationflags = 0
            
            if sys.platform == 'win32':
                # Windows下隐藏控制台窗口
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = subprocess.SW_HIDE
                creationflags = subprocess.CREATE_NO_WINDOW
            
            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=300,  # 5分钟超时
                startupinfo=startupinfo,
                creationflags=creationflags
            )
            
            if result.returncode != 0:
                print(f"Waifu2x error: {result.stderr.decode('utf-8', errors='ignore')}")
                return False
            
            # 读取处理后的图片
            if not os.path.exists(output_path):
                return False
            
            with open(output_path, 'rb') as f:
                new_image_data = f.read()
            
            # 更新容器中的图片
            with self.container.open(image_name, 'wb') as f:
                f.write(new_image_data)
            
            # 标记文件已修改
            self.container.dirty(image_name)
            
            # 如果有boss，通知它文件已修改
            if self.boss:
                try:
                    # 确保编辑器知道有修改
                    self.boss.set_modified()
                except:
                    pass
            
            return True
            
        except subprocess.TimeoutExpired:
            print(f"Timeout processing {image_name}")
            return False
        except Exception as e:
            print(f"Error processing {image_name}: {str(e)}")
            return False
        finally:
            # 清理临时文件
            try:
                shutil.rmtree(temp_dir)
            except:
                pass
    
    def build_waifu2x_command(self, input_path, output_path, settings):
        """构建waifu2x命令行"""
        cmd = [self.waifu2x_path]
        
        # 输入输出
        cmd.extend(['-i', input_path])
        cmd.extend(['-o', output_path])
        
        # 降噪等级
        noise_level = settings.get('noise_level', 1)
        if noise_level > 0:
            cmd.extend(['-n', str(noise_level)])
        
        # 放大倍数
        scale = settings.get('scale_factor', 2)
        if scale > 1:
            cmd.extend(['-s', str(scale)])
        
        # 模型
        model = settings.get('model_type', 'anime_style_art_rgb')
        # waifu2x-ncnn-vulkan 使用不同的模型参数
        # 这里假设使用 waifu2x-ncnn-vulkan
        # 如果是其他版本可能需要调整
        
        # GPU设置
        if settings.get('use_gpu', True):
            gpu_id = settings.get('gpu_id', 0)
            cmd.extend(['-g', str(gpu_id)])
        else:
            cmd.extend(['-g', '-1'])  # CPU模式
        
        # TTA模式
        if settings.get('tta_mode', False):
            cmd.append('-x')
        
        # 输出格式
        cmd.extend(['-f', 'png'])
        
        return cmd


class Waifu2xValidator:
    """验证waifu2x是否可用"""
    
    @staticmethod
    def validate(waifu2x_path):
        """验证waifu2x路径是否有效"""
        if not waifu2x_path or not os.path.exists(waifu2x_path):
            return False, "文件不存在"
        
        try:
            # Windows下隐藏控制台窗口
            startupinfo = None
            creationflags = 0
            
            if sys.platform == 'win32':
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = subprocess.SW_HIDE
                creationflags = subprocess.CREATE_NO_WINDOW
            
            result = subprocess.run(
                [waifu2x_path, '--help'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=5,
                startupinfo=startupinfo,
                creationflags=creationflags
            )
            
            # 检查输出是否包含waifu2x相关信息
            output = result.stdout.decode('utf-8', errors='ignore') + result.stderr.decode('utf-8', errors='ignore')
            if 'waifu2x' in output.lower():
                return True, "验证成功"
            else:
                return False, "不是有效的waifu2x可执行文件"
                
        except subprocess.TimeoutExpired:
            return False, "执行超时"
        except Exception as e:
            return False, f"验证失败: {str(e)}"

