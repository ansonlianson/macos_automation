#!/usr/bin/env python3
"""
全屏视频播放脚本
双击即可运行，无需任何配置
"""

import subprocess
import os

VIDEO_PATH = "/Users/anson/realtime-chat_OpenClaw/video/IAMEVERYWHERE.mp4"

def play_video():
    if not os.path.exists(VIDEO_PATH):
        print(f"错误：视频文件不存在: {VIDEO_PATH}")
        input("按回车键退出...")
        return
    
    print("正在全屏播放视频...")
    print(f"视频路径: {VIDEO_PATH}")
    
    # 使用 VLC 全屏播放
    subprocess.Popen(
        ["open", "-a", "VLC", "--args", "--fullscreen", VIDEO_PATH],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    
    print("播放已启动！")

if __name__ == "__main__":
    play_video()
    print("\n按回车键退出...")
    input()
