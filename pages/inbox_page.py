from selenium.webdriver.support.wait import WebDriverWait
# 导入元素可见判断条件，判断控件是否出现
from selenium.webdriver.support import expected_conditions as EC
# Appium定位方式枚举（ID/XPATH等）
from appium.webdriver.common.appiumby import AppiumBy

# 收件箱页面对象类，封装该页面所有元素、操作
class InboxPage:
    # 构造方法，接收全局driver
    def __init__(self, driver):
        # 接收测试用例传入的驱动
        self.driver = driver
        # 全局等待10秒
        self.wait = WebDriverWait(self.driver, 10)
        # 页面元素定位（收件箱专有元素）
        # 收件箱页面根布局，用于判断列表页加载完成
        self.inbox_title_loc = (AppiumBy.XPATH, "//android.widget.LinearLayout")
        # 右上角写邮件按钮
        self.write_mail_btn_loc = (AppiumBy.XPATH, "//android.webkit.WebView[@text=\"搜狐邮箱\"]/android.view.View/android.view.View/android.view.View[1]/android.view.View[2]")
        # 底部 Tab 栏"我的"标签
        self.mine_tab_loc = (AppiumBy.XPATH, "//android.view.View[@text=\"我的\"]")
        # 邮件标记按钮
        self.mark_btn_loc = (AppiumBy.XPATH, "//android.webkit.WebView[@text=\"搜狐邮箱\"]/android.view.View/android.view.View[2]/android.view.View[3]/android.view.View[1]")
        # 长按邮件后出现的多选勾选框，[1] 表示第一个
        self.mail_check_box_loc = (AppiumBy.XPATH, "(//android.widget.Image[@text=\"check\"])[1]")
        # 邮件详情页底部工具栏删除按钮
        self.delete_btn_loc = (AppiumBy.XPATH, "//android.webkit.WebView[@text=\"搜狐邮箱\"]/android.view.View/android.view.View[2]/android.view.View[3]/android.view.View[2]")
        # 收件箱列表第一条邮件条目，用于长按触发多选
        self.inbox_mail_item_loc = (AppiumBy.XPATH, "//android.widget.ListView/android.view.View[1]/android.view.View/android.view.View[1]")
        # 收件箱列表第二条邮件条目，用于批量多选
        self.inbox_mail_item_2_loc = (AppiumBy.XPATH, "//android.widget.ListView/android.view.View[2]/android.view.View/android.view.View[1]")
        # ===== 收件箱长按后的多选工具栏（[5] 系，与详情页 [3] 系工具栏区分，feature.txt 规定）=====
        # 多选工具栏"标记"按钮
        self.multi_mark_loc = (AppiumBy.XPATH, "//android.webkit.WebView[@text=\"搜狐邮箱\"]/android.view.View/android.view.View/android.view.View[5]/android.view.View[1]")
        # 多选工具栏"删除"按钮
        self.multi_delete_loc = (AppiumBy.XPATH, "//android.webkit.WebView[@text=\"搜狐邮箱\"]/android.view.View/android.view.View/android.view.View[5]/android.view.View[2]")
        # 多选工具栏"移动"按钮
        self.multi_move_loc = (AppiumBy.XPATH, "//android.webkit.WebView[@text=\"搜狐邮箱\"]/android.view.View/android.view.View/android.view.View[5]/android.view.View[3]")
        # 多选工具栏"AI 总结"按钮
        self.multi_ai_summary_loc = (AppiumBy.XPATH, "//android.webkit.WebView[@text=\"搜狐邮箱\"]/android.view.View/android.view.View/android.view.View[5]/android.view.View[4]")
        # 标记子菜单：标记未读
        self.mark_unread_loc = (AppiumBy.XPATH, "//android.widget.TextView[@text=\"标记未读\"]")
        # 标记子菜单：标记已读
        self.mark_read_loc = (AppiumBy.XPATH, "//android.widget.TextView[@text=\"标记已读\"]")
        # 标记子菜单：取消星标
        self.cancel_star_loc = (AppiumBy.XPATH, "//android.widget.TextView[@text=\"取消星标\"]")
        # 标记子菜单：标记星标
        self.mark_star_loc = (AppiumBy.XPATH, "//android.widget.TextView[@text=\"标记星标\"]")
        # 标记/移动子菜单的"取消"项
        self.submenu_cancel_loc = (AppiumBy.XPATH, "(//android.widget.TextView[@text=\"取消\"])[2]")
        # 移动文件选择页：文件夹根布局
        self.folder_root_loc = (AppiumBy.XPATH, "//android.widget.LinearLayout")
        # 移动目标：收件箱
        self.move_inbox_loc = (AppiumBy.XPATH, "//android.webkit.WebView[@text=\"搜狐邮箱\"]/android.view.View/android.view.View[2]/android.view.View[2]/android.view.View[1]")
        # 移动目标：已发送
        self.move_sent_loc = (AppiumBy.XPATH, "//android.webkit.WebView[@text=\"搜狐邮箱\"]/android.view.View/android.view.View[2]/android.view.View[2]/android.view.View[2]")
        # 移动目标：已删除
        self.move_deleted_loc = (AppiumBy.XPATH, "//android.webkit.WebView[@text=\"搜狐邮箱\"]/android.view.View/android.view.View[2]/android.view.View[2]/android.view.View[3]")
        # 移动目标：垃圾邮件
        self.move_spam_loc = (AppiumBy.XPATH, "//android.webkit.WebView[@text=\"搜狐邮箱\"]/android.view.View/android.view.View[2]/android.view.View[2]/android.view.View[4]")
        # 移动目标：用户自建文件夹（暂无，待定）
        self.move_user_folder_loc = (AppiumBy.XPATH, "//android.webkit.WebView[@text=\"搜狐邮箱\"]/android.view.View/android.view.View[2]/android.view.View[2]/android.view.View[5]")
        # 本 APP 删除邮件无确认/取消弹窗，直接移入"已删除"分类且可恢复，无需定位弹窗按钮
        self.delete_confirm_loc = None
        self.delete_cancel_loc = None

    # 等待收件箱页面加载完成
    def wait_inbox_title_visible(self):
        self.wait.until(EC.visibility_of_element_located(self.inbox_title_loc))

    # 点击写邮件按钮
    def click_write_mail_btn(self):
        ele = self.wait.until(EC.visibility_of_element_located(self.write_mail_btn_loc))
        ele.click()

    # 点击底部我的标签
    def click_mine_tab(self):
        tab_ele = self.wait.until(EC.visibility_of_element_located(self.mine_tab_loc))
        tab_ele.click()

    # 点击标记按钮
    def click_mark_btn(self):
        ele = self.wait.until(EC.visibility_of_element_located(self.mark_btn_loc))
        ele.click()

    # 长按收件箱列表邮件条目，触发多选模式（mobile: longClickGesture 走 UiObject2 原生长按，规避 W3C 指针注入权限报错）
    def long_press_mail_item(self):
        ele = self.wait.until(EC.visibility_of_element_located(self.inbox_mail_item_loc))
        rect = ele.rect
        cx = rect['x'] + rect['width'] / 2
        cy = rect['y'] + rect['height'] / 2
        self.driver.execute_script('mobile: longClickGesture', {
            'x': cx, 'y': cy, 'duration': 1000
        })

    # 长按收件箱列表第二条邮件条目，多选模式下追加勾选
    def long_press_second_mail_item(self):
        ele = self.wait.until(EC.visibility_of_element_located(self.inbox_mail_item_2_loc))
        rect = ele.rect
        cx = rect['x'] + rect['width'] / 2
        cy = rect['y'] + rect['height'] / 2
        self.driver.execute_script('mobile: longClickGesture', {
            'x': cx, 'y': cy, 'duration': 1000
        })

    # 勾选已长按唤起的多选框
    def check_mail_box(self):
        ele = self.wait.until(EC.visibility_of_element_located(self.mail_check_box_loc))
        ele.click()

    # 下拉刷新收件箱列表（从顶部向下滑动触发刷新）
    def pull_down_refresh(self):
        # 使用 mobile: swipeGesture 执行下拉，兼容 Appium 2.x
        self.driver.execute_script('mobile: swipeGesture', {
            'left': 400, 'top': 300, 'width': 200, 'height': 200,
            'direction': 'down',
            'percent': 0.6,
            'speed': 2000
        })

    # 点击收件箱列表第一条邮件，进入详情页
    def click_inbox_mail_item(self):
        ele = self.wait.until(EC.visibility_of_element_located(self.inbox_mail_item_loc))
        ele.click()

    # 点击删除按钮（本 APP 无确认弹窗，删除后邮件直接移入"已删除"分类）
    def click_delete_btn(self):
        ele = self.wait.until(EC.visibility_of_element_located(self.delete_btn_loc))
        ele.click()

    # ===== 收件箱多选工具栏操作（[5] 系，与详情页 [3] 系工具栏区分）=====
    # 点击多选工具栏"标记"按钮
    def click_multi_mark(self):
        ele = self.wait.until(EC.visibility_of_element_located(self.multi_mark_loc))
        ele.click()

    # 点击多选工具栏"删除"按钮（无确认弹窗）
    def click_multi_delete(self):
        ele = self.wait.until(EC.visibility_of_element_located(self.multi_delete_loc))
        ele.click()

    # 点击多选工具栏"移动"按钮，唤起文件夹选择
    def click_multi_move(self):
        ele = self.wait.until(EC.visibility_of_element_located(self.multi_move_loc))
        ele.click()