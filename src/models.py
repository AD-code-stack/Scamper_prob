"""追踪路由收集的数据模型。"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional


@dataclass
class HopInfo:
    """追踪路由中单个跳跃的信息。"""
    hop_number: int
    ip_address: str  # 无响应时为 "***"
    rtt_ms: float    # 无响应时为 -1.0


@dataclass
class TracerouteResult:
    """单次追踪路由执行的结果。"""
    target_ip: str
    probe_source: str
    hop_count: int
    hops: List[HopInfo]
    success: bool
    error_message: Optional[str] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class BatchResult:
    """批处理的结果。"""
    total_combinations: int
    successful: int
    failed: int
    no_response: int
    results: List[TracerouteResult]
    start_time: str
    end_time: str
    duration_seconds: float
