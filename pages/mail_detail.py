# 导入显性等待工具，用来等待元素加载
from selenium.webdriver.support.wait import WebDriverWait
# 导入元素可见判断条件，判断控件是否出现
from selenium.webdriver.support import expected_conditions as EC
# Appium定位方式枚举（ID/XPATH等）
from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException

# 邮件详情页PO类，统一存放页面元素、页面操作
class MailDetailPage:
    # 构造方法，接收测试用例传过来的驱动driver
    def __init__(self, driver):
        # 保存全局驱动，所有方法共用
        self.driver = driver
        # 全局等待10秒，页面查找元素统一等待时长
        self.wait = WebDriverWait(self.driver, 10)
        # 1.页面元素定位
        # 收件箱列表第一条邮件条目
        self.mail_item = (AppiumBy.XPATH, "//android.widget.ListView/android.view.View[1]/android.view.View/android.view.View[1]")
        # 详情页顶部左上角返回按钮
        self.back_btn = (AppiumBy.XPATH, "//android.webkit.WebView[@text=\"搜狐邮箱\"]/android.view.View/android.view.View[2]/android.view.View[1]/android.view.View[1]")
        # 详情页附件区域
        self.attachment_area = (AppiumBy.XPATH, "//android.webkit.WebView[@text=\"搜狐邮箱\"]/android.view.View/android.view.View[2]/android.view.View[2]/android.view.View[3]/android.view.View")
        # 详情页标识文本，用于判断详情页加载完成
        self.detail_title = (AppiumBy.XPATH, "(//android.widget.TextView[@text=\"发自搜狐邮箱客户端\"])[1]")
        # 备选详情页标识：原始邮件文本（部分邮件无底部标识时用）
        self.original_mail_title = (AppiumBy.XPATH, "//android.widget.TextView[@text=\"原始邮件\"]")
        # 详情页底部工具栏更多（三个点）按钮
        self.more_btn_loc = (AppiumBy.XPATH, "//android.webkit.WebView[@text=\"搜狐邮箱\"]/android.view.View/android.view.View[2]/android.view.View[3]/android.view.View[4]")
        # 详情页底部工具栏"回复/转发"菜单按钮（[3]，点击后弹出 回复/转发/取消）
        self.reply_menu_btn_loc = (AppiumBy.XPATH, "//android.webkit.WebView[@text=\"搜狐邮箱\"]/android.view.View/android.view.View[2]/android.view.View[3]/android.view.View[3]")
        # 回复/转发菜单中的"回复"项
        self.reply_item_loc = (AppiumBy.XPATH, "//android.widget.TextView[@text=\"回复\"]")
        # 回复/转发菜单中的"转发"项
        self.forward_item_loc = (AppiumBy.XPATH, "//android.widget.TextView[@text=\"转发\"]")
        # 写邮件编辑页正文输入框，用于判断跳转成功
        self.edit_page_tag_loc = (AppiumBy.XPATH, "//android.widget.EditText[@resource-id=\"letterContent\"]")
        # 更多菜单首个功能项
        self.menu_item_loc = (AppiumBy.XPATH, "//android.widget.TextView[@text=\"移动\"]")
        # 详情页顶部"上一封"按钮
        self.prev_mail_btn = (AppiumBy.XPATH, "//android.webkit.WebView[@text=\"搜狐邮箱\"]/android.view.View/android.view.View[2]/android.view.View[1]/android.view.View[3]")
        # 详情页顶部"下一封"按钮
        self.next_mail_btn = (AppiumBy.XPATH, "//android.webkit.WebView[@text=\"搜狐邮箱\"]/android.view.View/android.view.View[2]/android.view.View[1]/android.view.View[4]")
        # 详情页顶部"AI 助手"入口按钮
        self.ai_entry_btn = (AppiumBy.XPATH, "//android.webkit.WebView[@text=\"搜狐邮箱\"]/android.view.View/android.view.View[2]/android.view.View[1]/android.view.View[2]")
        # AI 助手页面"智能回复"入口（进入后才会显示输入框）
        self.ai_smart_reply_loc = (AppiumBy.XPATH, "//android.webkit.WebView[@text=\"搜狐邮箱\"]/android.view.View/android.view.View[2]/android.view.View[4]/android.view.View/android.view.View[2]")
        # AI 助手页面文字输入框
        self.ai_input_box = (AppiumBy.XPATH, "//android.webkit.WebView[@text=\"搜狐邮箱\"]/android.view.View/android.view.View[4]/android.view.View[2]/android.widget.EditText")
        # AI 助手页面"开始生成"按钮
        self.ai_generate_btn_loc = (AppiumBy.XPATH, "//android.widget.Button[@text=\"开始生成\"]")
        # AI 助手页面生成结果文本区域
        self.ai_content_text = (AppiumBy.XPATH, "//android.view.View[@resource-id=\"displayContainer\"]/android.view.View[2]/android.view.View[1]")


    # 操作：点击邮件列表条目，进入详情页
    def click_mail_list_item(self):
        # 等待邮件条目元素加载完成
        ele = self.wait.until(EC.visibility_of_element_located(self.mail_item))
        # 执行点击操作
        ele.click()

    # 操作：点击返回按钮，回到收件箱列表
    def click_back_btn(self):
        self.wait.until(EC.visibility_of_element_located(self.back_btn)).click()

    # 操作：点击附件区域预览附件（无附件时跳过，不阻塞用例）
    def click_attachment(self):
        try:
            self.wait.until(EC.visibility_of_element_located(self.attachment_area)).click()
        except TimeoutException:
            print("  [提示] 当前邮件无附件区域，跳过点击")

    # 操作：上下滑动页面，查看超长邮件内容
    # 向上滑动查看长文本
    def scroll_long_text(self):
        # start_x, start_y 起点；end_x, end_y 终点；duration 滑动时长毫秒
        self.driver.swipe(start_x=500, start_y=1500, end_x=500, end_y=300, duration=800)

    # 操作：等待详情页面完全加载（隐性断言页面跳转成功）
    def wait_detail_page_loaded(self):
        # 依次尝试三个标识：发自搜狐邮箱客户端 → 原始邮件 → 返回按钮
        try:
            self.wait.until(EC.visibility_of_element_located(self.detail_title))
        except TimeoutException:
            try:
                self.wait.until(EC.visibility_of_element_located(self.original_mail_title))
            except TimeoutException:
                self.wait.until(EC.visibility_of_element_located(self.back_btn))

    # 操作：长按AI生成内容实现复制（mobile: longClickGesture 原生长按，规避 W3C 指针注入权限报错）
    def copy_ai_content(self):
        # 等待AI内容元素加载完成
        ele = self.wait.until(EC.visibility_of_element_located(self.ai_content_text))
        # 长按元素1000毫秒唤起复制菜单
        rect = ele.rect
        cx = rect['x'] + rect['width'] / 2
        cy = rect['y'] + rect['height'] / 2
        self.driver.execute_script('mobile: longClickGesture', {
            'x': cx, 'y': cy, 'duration': 1000
        })

    # 以下方法原位于 InboxPage，实际属于详情页（test_mail.py 通过 self.detail.* 调用）

    # 点击底部工具栏"回复/转发"菜单按钮，弹出 回复/转发/取消
    # 点完按钮显式等待菜单项出现，未出现则重试一次，兼容菜单动画吞点击的情况
    def click_reply_menu_btn(self):
        try:
            self.wait.until(EC.visibility_of_element_located(self.reply_menu_btn_loc)).click()
            self.wait.until(EC.visibility_of_element_located(self.reply_item_loc))
        except Exception:
            self.wait.until(EC.visibility_of_element_located(self.reply_menu_btn_loc)).click()
            self.wait.until(EC.visibility_of_element_located(self.reply_item_loc))

    # 点击回复按钮（菜单弹出后）
    def click_reply_btn(self):
        ele = self.wait.until(EC.visibility_of_element_located(self.reply_item_loc))
        ele.click()

    # 点击转发按钮（菜单弹出后）
    def click_forward_btn(self):
        ele = self.wait.until(EC.visibility_of_element_located(self.forward_item_loc))
        ele.click()

    # 点击更多按钮唤起菜单
    def click_more_btn(self):
        ele = self.wait.until(EC.visibility_of_element_located(self.more_btn_loc))
        ele.click()

    # 点击菜单内功能选项
    def click_menu_item(self):
        ele = self.wait.until(EC.visibility_of_element_located(self.menu_item_loc))
        ele.click()

    # 等待编辑页面加载完成
    def wait_edit_page_load(self):
        self.wait.until(EC.visibility_of_element_located(self.edit_page_tag_loc))

    # 点击上一封按钮
    def click_prev_mail(self):
        ele = self.wait.until(EC.visibility_of_element_located(self.prev_mail_btn))
        ele.click()

    # 点击下一封按钮
    def click_next_mail(self):
        ele = self.wait.until(EC.visibility_of_element_located(self.next_mail_btn))
        ele.click()

    # 点击AI助手入口唤起页面
    def click_ai_entry(self):
        ele = self.wait.until(EC.visibility_of_element_located(self.ai_entry_btn))
        ele.click()

    # 点击AI助手页面的"智能回复"入口，进入输入框界面
    def click_ai_smart_reply(self):
        ele = self.wait.until(EC.visibility_of_element_located(self.ai_smart_reply_loc))
        ele.click()

    # 激活AI输入框并输入文字（需先点智能回复进入输入框界面）
    def input_ai_text(self, text):
        ele = self.wait.until(EC.visibility_of_element_located(self.ai_input_box))
        ele.click()
        ele.send_keys(text)

    # 在写邮件编辑页正文输入框（letterContent）输入文字
    def input_edit_text(self, text):
        ele = self.wait.until(EC.visibility_of_element_located(self.edit_page_tag_loc))
        ele.click()
        ele.send_keys(text)
