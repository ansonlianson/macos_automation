# -*- coding: utf-8 -*-
"""
全屏视频播放模块

功能：
- 监听指定消息，触发全屏视频播放
- 可以独立运行在其他 Mac 上
"""

import subprocess
import os

# 使用绝对路径
VIDEO_PATH = "/Users/anson/realtime-chat_OpenClaw/LOOI_VideoPlayer/video.mp4"

# 监听关键词
TRIGGER_KEYWORDS = ["I_AM_EVERYWHERE", "I AM EVERYWHERE", "i_am_everywhere", "i am everywhere"]


def is_trigger_message(message: str) -> bool:
    """检查消息是否包含触发关键词"""
    if not message:
        return False
    message_upper = message.upper()
    return any(keyword.upper() in message_upper for keyword in TRIGGER_KEYWORDS)


def play_video_fullscreen():
    """全屏循环播放视频"""
    try:
        if not os.path.exists(VIDEO_PATH):
            print(f"[视频] 视频文件不存在: {VIDEO_PATH}")
            return False
        
        print(f"[视频] 开始全屏循环播放: {VIDEO_PATH}")
        
        # 杀掉现有 VLC
        subprocess.run(["pkill", "-f", "VLC"], capture_output=True)
        
        import time
        time.sleep(0.2)
        
        # 使用 VLC 全屏循环播放
        subprocess.Popen([
            "open", "-a", "VLC",
            "--args",
            "--fullscreen",
            "--loop",
            "--no-video-title-show",
            VIDEO_PATH
        ])
        
        print("[视频] 已启动全屏循环播放")
        return True
        
    except Exception as e:
        print(f"[视频] 播放失败: {str(e)}")
        return False


if __name__ == "__main__":
    print("=" * 50)
    print("全屏视频播放测试")
    print("=" * 50)
    print(f"视频路径: {VIDEO_PATH}")
    print(f"触发词: {TRIGGER_KEYWORDS}")
    print("=" * 50)
    
    play_video_fullscreen()
