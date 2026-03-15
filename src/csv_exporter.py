"""CSV导出功能。"""

import csv
from typing import List
from models import TracerouteResult
from exceptions import ExportError


def export_to_csv(results: List[TracerouteResult], output_path: str) -> None:
    """将追踪路由结果导出到CSV文件。
    
    参数:
        results: TracerouteResult对象列表
        output_path: 输出CSV文件路径
        
    抛出:
        ExportError: 如果导出失败
    """
    if not results:
        raise ExportError("没有结果可导出")
    
    try:
        # 查找最大跳跃数以确定列数
        max_hops = max((r.hop_count for r in results), default=0)
        
        # 构建表头
        headers = ["target_ip", "probe_source", "hop_count"]
        for i in range(1, max_hops + 1):
            headers.append(f"hop_{i}_ip")
            headers.append(f"hop_{i}_rtt_ms")
        
        # 写入CSV
        with open(output_path, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            
            for result in results:
                row = [result.target_ip, result.probe_source, result.hop_count]
                
                # 添加跳跃数据
                for i in range(1, max_hops + 1):
                    # 查找具有此编号的跳跃
                    hop = next((h for h in result.hops if h.hop_number == i), None)
                    
                    if hop:
                        row.append(hop.ip_address)
                        row.append(hop.rtt_ms)
                    else:
                        row.append("***")
                        row.append(-1.0)
                
                writer.writerow(row)
    
    except IOError as e:
        raise ExportError(f"写入CSV文件失败: {e}")
    except Exception as e:
        raise ExportError(f"CSV导出失败: {e}")
