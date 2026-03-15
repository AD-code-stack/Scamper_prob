"""Scamper执行功能。"""

import subprocess
import shutil
from typing import Optional
from exceptions import ExecutionError


DEFAULT_TIMEOUT = 60


def execute_traceroute(target_ip: str, probe_source: str = None,
                       timeout: int = DEFAULT_TIMEOUT) -> str:
    """执行scamper追踪路由命令。
    
    参数:
        target_ip: 目标IP地址
        probe_source: 探针源标识（仅用于记录，不影响scamper执行）
        timeout: 超时时间（秒），默认值：60
        
    返回:
        原始scamper输出
        
    抛出:
        ExecutionError: 如果执行失败
        
    注意:
        scamper会自动选择源IP地址（根据路由表）。
    """
    # 检查scamper是否可用
    if not shutil.which("scamper"):
        raise ExecutionError("scamper未在PATH中找到")
    
    # 构建scamper命令
    # -c trace: 执行追踪路由
    # -O json: JSON输出格式
    # -i: 从命令行指定IP地址
    # 通过stdin传递IP，避免交互模式
    command = [
        "scamper",
        "-c", "trace",
        "-O", "json",
        "-i", target_ip
    ]
    
    try:
        # 使用stdin=subprocess.DEVNULL避免scamper等待输入
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout,
            stdin=subprocess.DEVNULL
        )
        
        if result.returncode != 0:
            raise ExecutionError(
                f"scamper执行失败，退出代码 {result.returncode}: "
                f"{result.stderr}"
            )
        
        return result.stdout
    
    except subprocess.TimeoutExpired:
        raise ExecutionError(
            f"scamper执行超时，超时时间 {timeout} 秒"
        )
    except Exception as e:
        raise ExecutionError(f"scamper执行失败: {str(e)}")
