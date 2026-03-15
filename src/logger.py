"""收集器的日志记录基础设施。"""

import logging
from datetime import datetime
from typing import Dict, Any, Optional


class CollectorLogger:
    """追踪路由收集操作的日志记录器。"""
    
    def __init__(self, log_file: Optional[str] = None):
        """初始化日志记录器。
        
        参数:
            log_file: 可选的日志文件路径。如果为None，仅记录到控制台。
        """
        self.logger = logging.getLogger("scamper_collector")
        self.logger.setLevel(logging.DEBUG)
        
        # 控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        # 文件处理器（如果指定）
        if log_file:
            file_handler = logging.FileHandler(log_file)
            file_handler.setLevel(logging.DEBUG)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
        
        # 统计信息
        self.successful = 0
        self.failed = 0
        self.no_response = 0
        self.start_time = None
        self.end_time = None
    
    def log_error(self, error_type: str, details: Dict[str, Any], 
                  context: Dict[str, Any]) -> None:
        """记录带有上下文的错误。
        
        参数:
            error_type: 错误类型（例如 "ParseError"、"ExecutionError"）
            details: 错误详情
            context: 上下文信息（target_ip等）
        """
        message = f"{error_type}: {details.get('message', '未知错误')}"
        if context:
            context_str = ", ".join(f"{k}={v}" for k, v in context.items())
            message += f" | 上下文: {context_str}"
        self.logger.error(message)
        self.failed += 1
    
    def log_success(self, target_ip: str, hop_count: int) -> None:
        """记录成功的追踪路由。
        
        参数:
            target_ip: 目标IP地址
            hop_count: 跳跃数
        """
        self.logger.info(
            f"成功: {target_ip} ({hop_count} 跳)"
        )
        self.successful += 1
    
    def log_no_response(self, target_ip: str) -> None:
        """记录无响应结果。
        
        参数:
            target_ip: 目标IP地址
        """
        self.logger.warning(
            f"无响应: {target_ip}"
        )
        self.no_response += 1
    
    def log_summary(self, total: int, success: int, failed: int, 
                    no_response: int) -> None:
        """记录处理摘要。
        
        参数:
            total: 处理的总目标数
            success: 成功结果数
            failed: 失败结果数
            no_response: 无响应结果数
        """
        self.logger.info(
            f"摘要: 总数={total}, 成功={success}, "
            f"失败={failed}, 无响应={no_response}"
        )
