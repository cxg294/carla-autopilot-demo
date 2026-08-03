"""FFmpeg 屏幕录制工具。"""

from __future__ import annotations

import subprocess
import time
from pathlib import Path


def record_window(
    output_path: str,
    duration: float = 15.0,
    window_title: str = "CarlaUE4",
    fps: int = 30,
    resolution: str = "1280x720",
) -> subprocess.Popen:
    """使用 FFmpeg 录制指定窗口。

    Args:
        output_path: 输出 MP4 路径
        duration: 录制时长（秒）
        window_title: 窗口标题（用于 gdigrab 定位）
        fps: 帧率
        resolution: 输出分辨率 WxH
    """
    output_path = str(Path(output_path).resolve())

    cmd = [
        "ffmpeg",
        "-y",
        "-f", "gdigrab",
        "-framerate", str(fps),
        "-i", f"title={window_title}",
        "-t", str(duration),
        "-vf", f"scale={resolution},setsar=1",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "23",
        "-pix_fmt", "yuv420p",
        output_path,
    ]
    return subprocess.Popen(cmd)


def wait_recording(proc: subprocess.Popen, timeout: float = 30.0) -> bool:
    """等待录制完成。"""
    try:
        proc.wait(timeout=timeout)
        return proc.returncode == 0
    except subprocess.TimeoutExpired:
        proc.kill()
        return False


def compress_video(
    input_path: str,
    output_path: str,
    crf: int = 28,
    resolution: str = "1280x720",
) -> bool:
    """压缩视频。"""
    cmd = [
        "ffmpeg",
        "-y",
        "-i", str(Path(input_path).resolve()),
        "-vf", f"scale={resolution},setsar=1",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", str(crf),
        "-pix_fmt", "yuv420p",
        str(Path(output_path).resolve()),
    ]
    result = subprocess.run(cmd, capture_output=True)
    return result.returncode == 0
