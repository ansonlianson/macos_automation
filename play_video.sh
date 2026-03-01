#!/bin/bash
# 全屏视频播放监听器
# 双击即可运行，无需任何配置

cd "$(dirname "$0")"

# 激活虚拟环境并运行
source venv/bin/activate

# 导入并运行视频播放
python3 -c "
import asyncio
import subprocess

VIDEO_PATH = '/Users/anson/realtime-chat_OpenClaw/video/IAMEVERYWHERE.mp4'

def play():
    print('正在全屏播放视频...')
    subprocess.Popen(
        ['open', '-a', 'VLC', '--args', '--fullscreen', VIDEO_PATH],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    print('播放已启动')

play()
"

echo "按回车键退出..."
read
