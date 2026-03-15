"""自定义异常类。"""


class ParseError(Exception):
    """解析失败时抛出（CSV或scamper输出）。"""
    pass


class ExecutionError(Exception):
    """Scamper执行失败时抛出。"""
    pass


class ExportError(Exception):
    """CSV导出失败时抛出。"""
    pass
