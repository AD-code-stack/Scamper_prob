"""追踪路由结果解析功能。"""

import json
from typing import Optional
from models import TracerouteResult, HopInfo
from exceptions import ParseError


def parse_traceroute_result(scamper_output: str, target_ip: str) -> TracerouteResult:
    """解析scamper追踪路由输出。
    
    参数:
        scamper_output: 原始scamper JSON输出（可能包含多个JSON对象）
        target_ip: 目标IP地址
        
    返回:
        包含解析数据的TracerouteResult对象
        
    抛出:
        ParseError: 如果输出格式无效
    """
    if not scamper_output or not scamper_output.strip():
        return TracerouteResult(
            target_ip=target_ip,
            probe_source="localhost",
            hop_count=0,
            hops=[],
            success=False,
            error_message="scamper无输出"
        )
    
    # scamper输出多个JSON对象，需要逐行解析
    # 输出格式：cycle-start, trace, cycle-stop
    trace_data = None
    
    for line in scamper_output.strip().split('\n'):
        line = line.strip()
        if not line:
            continue
        
        try:
            data = json.loads(line)
            # 查找type为trace的对象
            if isinstance(data, dict) and data.get("type") == "trace":
                trace_data = data
                break
        except json.JSONDecodeError:
            continue
    
    if not trace_data:
        return TracerouteResult(
            target_ip=target_ip,
            probe_source="localhost",
            hop_count=0,
            hops=[],
            success=False,
            error_message="未找到trace数据"
        )
    
    # 提取跳跃信息
    hops = []
    hop_count = 0
    
    if "hops" in trace_data and trace_data["hops"]:
        for hop_data in trace_data["hops"]:
            hop_num = hop_data.get("probe_ttl", len(hops) + 1)
            
            # 检查跳跃是否有响应
            if "addr" in hop_data and hop_data["addr"]:
                ip_address = hop_data["addr"]
                # 提取RTT（scamper输出的是毫秒）
                rtt_ms = hop_data.get("rtt", -1.0)
                if isinstance(rtt_ms, (int, float)):
                    rtt_ms = float(rtt_ms)
                else:
                    rtt_ms = -1.0
            else:
                # 无响应的跳跃
                ip_address = "***"
                rtt_ms = -1.0
            
            hops.append(HopInfo(
                hop_number=hop_num,
                ip_address=ip_address,
                rtt_ms=rtt_ms
            ))
            hop_count = max(hop_count, hop_num)
    
    return TracerouteResult(
        target_ip=target_ip,
        probe_source="localhost",
        hop_count=hop_count,
        hops=hops,
        success=len(hops) > 0
    )
