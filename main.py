"""Scamper追踪路由数据收集器 - 主运行入口"""

import argparse
import sys
from pathlib import Path

# 添加src目录到Python路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.csv_parser import parse_targets
from src.batch_orchestrator import BatchOrchestrator
from src.csv_exporter import export_to_csv
from src.logger import CollectorLogger
from src.exceptions import ParseError, ExportError


def main():
    """主入口函数。"""
    parser = argparse.ArgumentParser(
        description="Scamper追踪路由数据收集器"
    )
    parser.add_argument(
        "--targets",
        required=True,
        help="包含目标IP的CSV文件路径"
    )
    parser.add_argument(
        "--output",
        required=True,
        help="输出CSV文件路径"
    )
    parser.add_argument(
        "--log",
        help="日志文件路径（可选）"
    )
    
    args = parser.parse_args()
    
    try:
        # 初始化日志记录器
        logger = CollectorLogger(log_file=args.log)
        
        # 解析输入文件
        print("正在解析目标IP...")
        targets = parse_targets(args.targets)
        print(f"找到 {len(targets)} 个目标IP")
        print("注意: scamper会自动使用本机IP作为源地址")
        
        # 处理批次
        print(f"正在处理 {len(targets)} 个目标...")
        orchestrator = BatchOrchestrator(logger=logger)
        result = orchestrator.process_batch(targets)
        
        # 导出结果
        print(f"正在导出结果到 {args.output}...")
        export_to_csv(result.results, args.output)
        
        # 打印摘要
        print("\n" + "="*50)
        print("处理完成")
        print("="*50)
        print(f"总目标数: {result.total_combinations}")
        print(f"成功: {result.successful}")
        print(f"失败: {result.failed}")
        print(f"无响应: {result.no_response}")
        print(f"耗时: {result.duration_seconds:.2f} 秒")
        print(f"输出文件: {args.output}")
        
        return 0
    
    except ParseError as e:
        print(f"解析错误: {e}", file=sys.stderr)
        return 1
    except ExportError as e:
        print(f"导出错误: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
