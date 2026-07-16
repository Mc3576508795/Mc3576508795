# 从当前同目录下inbox_page文件导入收件箱页面对象类
from .inbox_page import InboxPage
# 从当前同目录下mail_detail_page文件导入邮件详情页面对象类
from .mail_detail import MailDetailPage

# 定义向外暴露可导入的类，外部文件from pages import * 只会导入列表内的类
__all__ = ["InboxPage", "MailDetailPage"]