#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试MIDI文件播放功能

使用方法:
    python test_midi.py [midi文件路径]
"""

import os
import sys
import time
import pygame

# 添加soundrts到路径中
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from soundrts.lib import sound

def test_midi_file(midi_file):
    """测试播放指定的MIDI文件
    
    Args:
        midi_file: MIDI文件路径
    """
    print(f"测试播放MIDI文件: {midi_file}")
    
    if not os.path.exists(midi_file):
        print(f"错误: 找不到文件 {midi_file}")
        return False
    
    # 初始化Pygame
    pygame.init()
    
    # 初始化音频
    freq = 44100    # CD音质
    bitsize = -16   # 16位有符号
    channels = 2    # 立体声
    buffer = 1024   # 缓冲区大小
    
    try:
        pygame.mixer.init(freq, bitsize, channels, buffer)
        print("音频系统初始化成功")
    except pygame.error as e:
        print(f"初始化音频系统失败: {e}")
        return False
    
    # 初始化MIDI
    try:
        if hasattr(pygame, 'midi'):
            pygame.midi.init()
            print("MIDI系统初始化成功")
    except Exception as e:
        print(f"初始化MIDI系统失败: {e}")
        # 继续尝试，因为pygame.mixer也可以播放MIDI
    
    # 尝试加载并播放MIDI文件
    try:
        pygame.mixer.music.load(midi_file)
        print(f"成功加载MIDI文件: {midi_file}")
        
        # 设置音量
        pygame.mixer.music.set_volume(0.8)
        
        # 播放音乐
        pygame.mixer.music.play()
        
        # 打印信息
        print("MIDI文件正在播放...")
        print("按Ctrl+C停止播放")
        
        # 等待音乐播放完成
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)
            
        print("MIDI文件播放完成")
        return True
    
    except pygame.error as e:
        print(f"播放MIDI文件失败: {e}")
        return False
    finally:
        # 清理资源
        pygame.mixer.quit()
        if hasattr(pygame, 'midi') and pygame.midi.get_init():
            pygame.midi.quit()
        pygame.quit()

def main():
    """主函数"""
    # 检查命令行参数
    if len(sys.argv) > 1:
        midi_file = sys.argv[1]
    else:
        # 提示用户输入MIDI文件路径
        midi_file = input("请输入MIDI文件路径: ")
    
    # 测试MIDI文件
    test_midi_file(midi_file)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n用户中断，退出程序")
        # 清理资源
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()
            pygame.mixer.quit()
        if hasattr(pygame, 'midi') and pygame.midi.get_init():
            pygame.midi.quit()
        pygame.quit() 