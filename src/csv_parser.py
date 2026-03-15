"""CSV解析功能。"""

import csv
import re
from typing import List
from exceptions import ParseError


def _validate_ip(ip: str) -> bool:
    """验证IP地址格式（IPv4）。
    
    参数:
        ip: 要验证的IP地址字符串
        
    返回:
        如果是有效的IPv4格式则返回True，否则返回False
    """
    # 简单的IPv4验证
    pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
    if not re.match(pattern, ip):
        return False
    
    # 检查八位字节是否在有效范围内
    parts = ip.split('.')
    for part in parts:
        try:
            num = int(part)
            if num < 0 or num > 255:
                return False
        except ValueError:
            return False
    
    return True


def parse_targets(filepath: str) -> List[str]:
    """从CSV文件解析目标IP。
    
    参数:
        filepath: 包含目标IP的CSV文件路径
        
    返回:
        有效IP地址列表
        
    抛出:
        ParseError: 如果文件格式无效或IP格式错误
    """
    targets = []
    
    try:
        with open(filepath, 'r') as f:
            reader = csv.reader(f)
            for line_num, row in enumerate(reader, 1):
                # 跳过空行
                if not row or not row[0].strip():
                    continue
                
                # 跳过注释行
                if row[0].strip().startswith('#'):
                    continue
                
                ip = row[0].strip()
                
                # 验证IP格式
                if not _validate_ip(ip):
                    raise ParseError(
                        f"第 {line_num} 行的IP地址无效: '{ip}'"
                    )
                
                targets.append(ip)
    
    except FileNotFoundError:
        raise ParseError(f"文件未找到: {filepath}")
    except csv.Error as e:
        raise ParseError(f"CSV解析错误: {e}")
    
    if not targets:
        raise ParseError("文件中未找到有效的目标IP")
    
    return targets


def parse_probe_sources(filepath: str) -> List[str]:
    """从CSV文件解析探针源标识。
    
    参数:
        filepath: 包含探针源标识的CSV文件路径
        
    返回:
        探针源标识列表（可以是主机名、IP或任意标识符）
        
    抛出:
        ParseError: 如果文件格式无效
        
    注意:
        此函数不再验证IP格式，因为探针源仅用于记录标识，
        不会传递给scamper。可以填写主机名、IP或任意标识符。
    """
    sources = []
    
    try:
        with open(filepath, 'r') as f:
            reader = csv.reader(f)
            for line_num, row in enumerate(reader, 1):
                # 跳过空行
                if not row or not row[0].strip():
                    continue
                
                # 跳过注释行
                if row[0].strip().startswith('#'):
                    continue
                
                identifier = row[0].strip()
                sources.append(identifier)
    
    except FileNotFoundError:
        raise ParseError(f"文件未找到: {filepath}")
    except csv.Error as e:
        raise ParseError(f"CSV解析错误: {e}")
    
    if not sources:
        raise ParseError("文件中未找到有效的探针源标识")
    
    return sources
