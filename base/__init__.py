# 从当前base目录下的驱动文件导入驱动封装方法
from .sohu_mail_driver import get_mail_driver
# 定义允许外部直接导入的对象，限制导出范围
__all__ = ["get_mail_driver"]
