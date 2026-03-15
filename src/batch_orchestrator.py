"""批处理协调。"""

from typing import List
from datetime import datetime
from models import TracerouteResult, BatchResult
from scamper_executor import execute_traceroute
from result_parser import parse_traceroute_result
from logger import CollectorLogger
from exceptions import ExecutionError, ParseError


class BatchOrchestrator:
    """协调批处理追踪路由任务。"""
    
    def __init__(self, logger: CollectorLogger = None):
        """初始化批处理协调器。
        
        参数:
            logger: 可选的CollectorLogger实例
        """
        self.logger = logger or CollectorLogger()
    
    def process_batch(self, targets: List[str],
                      output_path: str = None) -> BatchResult:
        """处理所有目标IP的追踪路由。
        
        参数:
            targets: 目标IP地址列表
            output_path: 可选的CSV导出路径
            
        返回:
            包含统计信息和结果的BatchResult
        """
        start_time = datetime.now()
        results = []
        successful = 0
        failed = 0
        no_response = 0
        
        total_targets = len(targets)
        
        # 处理每个目标
        for target_ip in targets:
            try:
                # 执行追踪路由
                scamper_output = execute_traceroute(target_ip)
                
                # 解析结果
                result = parse_traceroute_result(
                    scamper_output, target_ip
                )
                
                results.append(result)
                
                if result.success:
                    if result.hop_count > 0:
                        self.logger.log_success(target_ip, result.hop_count)
                        successful += 1
                    else:
                        self.logger.log_no_response(target_ip)
                        no_response += 1
                else:
                    self.logger.log_no_response(target_ip)
                    no_response += 1
            
            except (ExecutionError, ParseError) as e:
                self.logger.log_error(
                    type(e).__name__,
                    {"message": str(e)},
                    {"target_ip": target_ip}
                )
                failed += 1
                
                # 创建失败结果
                result = TracerouteResult(
                    target_ip=target_ip,
                    probe_source="localhost",
                    hop_count=0,
                    hops=[],
                    success=False,
                    error_message=str(e)
                )
                results.append(result)
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        # 记录摘要
        self.logger.log_summary(total_targets, successful, failed, 
                               no_response)
        
        return BatchResult(
            total_combinations=total_targets,
            successful=successful,
            failed=failed,
            no_response=no_response,
            results=results,
            start_time=start_time.isoformat(),
            end_time=end_time.isoformat(),
            duration_seconds=duration
        )
