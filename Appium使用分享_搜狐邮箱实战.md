# 《Appium App 自动化使用分享》

> 基于搜狐邮箱 Android 客户端自动化测试项目实战

---

## 一、环境准备

### 1.1 下载与安装

| 工具 | 版本要求 | 安装方式 |
|------|----------|----------|
| Appium Server | 2.x | `npm install -g appium` |
| Appium Inspector | 最新 | 官网下载 GUI 客户端 |
| Python | 3.12+ | python.org 下载 |
| Android SDK | API 32+ | Android Studio → SDK Manager |
| 模拟器 | Android 12 | MuMu / Nox / Android Emulator |
| appium-python-client | 最新 | `pip install appium-python-client` |
| selenium | 4.x | `pip install selenium` |
| pytest | 8.x | `pip install pytest pytest-html` |

安装验证：

```bash
# 检查 Appium 服务
appium --version
# 应该输出 2.x.x

# 检查 Python 包
pip list | findstr appium
pip list | findstr pytest
```

### 1.2 项目结构

项目采用经典的三层 PO（Page Object Model）架构：

```
sohu_mail_PyProject/
├── base/                      # 第一层：驱动层
│   ├── __init__.py            # 导出 get_mail_driver
│   └── sohu_mail_driver.py    # Appium 驱动封装
├── pages/                     # 第二层：页面对象层
│   ├── __init__.py            # 导出 InboxPage, MailDetailPage
│   ├── inbox_page.py          # 收件箱页面对象
│   └── mail_detail.py         # 邮件详情页面对象
├── test_mail.py               # 第三层：测试用例层（32个用例）
├── pytest.ini                 # pytest 配置
├── feature.txt                # 功能与元素定位说明
├── reports/                   # 测试报告输出
└── results/                   # 运行日志
```

### 1.3 前置准备

1. 启动 Appium 服务：终端运行 `appium`（默认监听 `127.0.0.1:4723`）
2. 启动 Android 模拟器，确保 ADB 可连接
3. 搜狐邮箱 App 已安装且登录账号（`noReset=True` 保留登录态）

---

## 二、核心功能演示

### 2.1 功能一：驱动封装（base 层）

**驱动层负责：** 统一管理 Appium 连接参数、设备配置、全局等待。

文件：`base/sohu_mail_driver.py`

```python
# 导入Appium核心驱动
from appium import webdriver
# 导入UiAutomator2配置类
from appium.options.android import UiAutomator2Options

# 封装获取appium驱动的公共方法
def get_mail_driver():
    # 实例化安卓UiAutomator2配置对象
    options = UiAutomator2Options()

    # 【关键】配置被测设备与App参数
    options.set_capability("platformName", "Android")                 # 系统平台
    options.set_capability("appium:platformVersion", "12")            # 系统版本
    options.set_capability("appium:deviceName", "127.0.0.1:62001")    # 设备地址
    options.set_capability("appium:appPackage",
                           "com.sohu.mail.client.cordova")            # 应用包名
    options.set_capability("appium:appActivity",
                           "org.apache.cordova.license.LicenseActivity") # 启动Activity
    options.set_capability("appium:noReset", True)    # 不重置App数据（保留登录）
    options.set_capability("appium:automationName",
                           "uiautomator2")            # 自动化引擎

    # 连接Appium服务，返回驱动对象
    driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
    driver.implicitly_wait(10)  # 全局隐式等待10秒
    return driver
```

**关键设计说明：**

1. **`noReset=True`**：保留登录缓存，每条用例不重新登录，大幅提升执行效率
2. **隐式等待 10s**：全局兜底，元素未出现时最多等待 10 秒再抛异常
3. **UiAutomator2Options**：Appium 2.x 推荐的新版配置类，替代旧版 DesiredCapabilities

---

### 2.2 功能二：页面对象设计（pages 层）

**页面对象层负责：** 封装页面的元素定位和操作，对外只暴露语义化的方法名。

#### 收件箱页面对象（inbox_page.py）

```python
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from appium.webdriver.common.appiumby import AppiumBy

class InboxPage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(self.driver, 10)  # 显性等待

        # 【定位方式1】XPATH绝对路径 — 收件箱页面根布局
        self.inbox_title_loc = (AppiumBy.XPATH,
            "//android.widget.LinearLayout")

        # 【定位方式2】XPATH层级+文本组合 — 标记按钮
        self.mark_btn_loc = (AppiumBy.XPATH,
            "//android.webkit.WebView[@text=\"搜狐邮箱\"]"
            "/android.view.View/android.view.View[2]"
            "/android.view.View[3]/android.view.View[1]")

        # 【定位方式3】List索引 — 第一封邮件
        self.inbox_mail_item_loc = (AppiumBy.XPATH,
            "//android.widget.ListView/android.view.View[1]"
            "/android.view.View/android.view.View[1]")

    # 语义化操作：等待收件箱加载
    def wait_inbox_title_visible(self):
        self.wait.until(EC.visibility_of_element_located(
            self.inbox_title_loc))

    # 语义化操作：长按邮件触发多选
    def long_press_mail_item(self):
        ele = self.wait.until(EC.visibility_of_element_located(
            self.inbox_mail_item_loc))
        rect = ele.rect
        cx = rect['x'] + rect['width'] / 2
        cy = rect['y'] + rect['height'] / 2
        # 使用mobile: longClickGesture规避W3C权限报错
        self.driver.execute_script('mobile: longClickGesture', {
            'x': cx, 'y': cy, 'duration': 1000
        })

    # 语义化操作：下拉刷新
    def pull_down_refresh(self):
        self.driver.execute_script('mobile: swipeGesture', {
            'left': 400, 'top': 300, 'width': 200, 'height': 200,
            'direction': 'down', 'percent': 0.6, 'speed': 2000
        })
```

**三种定位方式对比：**

| 定位方式 | 示例 | 适用场景 |
|----------|------|----------|
| XPATH 绝对路径 | `//android.view.View[2]/...` | WebView 页面元素（搜狐邮箱基于 Cordova） |
| XPATH + 文本 | `//*[@text="标记未读"]` | 有明确文字的按钮、菜单项 |
| XPATH + 资源ID | `//*[@resource-id="letterContent"]` | 有 resource-id 的输入框 |

#### 邮件详情页面对象（mail_detail.py）

```python
class MailDetailPage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(self.driver, 10)

        # 底部工具栏按钮 — [3]系与[5]系的区别
        self.reply_menu_btn_loc = (AppiumBy.XPATH,
            "//android.webkit.WebView[@text=\"搜狐邮箱\"]"
            "/android.view.View/android.view.View[2]"
            "/android.view.View[3]/android.view.View[3]")

        # AI助手入口
        self.ai_entry_btn = (AppiumBy.XPATH,
            "//android.webkit.WebView[@text=\"搜狐邮箱\"]"
            "/android.view.View/android.view.View[2]"
            "/android.view.View[1]/android.view.View[2]")

    # 点击回复菜单（兼容动画吞点击：失败后重试一次）
    def click_reply_menu_btn(self):
        try:
            self.wait.until(EC.visibility_of_element_located(
                self.reply_menu_btn_loc)).click()
            self.wait.until(EC.visibility_of_element_located(
                self.reply_item_loc))
        except Exception:
            self.wait.until(EC.visibility_of_element_located(
                self.reply_menu_btn_loc)).click()
            self.wait.until(EC.visibility_of_element_located(
                self.reply_item_loc))

    # 向上滑动查看超长邮件
    def scroll_long_text(self):
        self.driver.swipe(
            start_x=500, start_y=1500,
            end_x=500, end_y=300,    # 垂直滑动
            duration=800)
```

---

### 2.3 功能三：测试用例实现（test_mail.py）

**用例层负责：** 编写业务场景，驱动页面对象完成操作，断言和记录结果。

```python
import unittest
from base import get_mail_driver
from pages import InboxPage, MailDetailPage

class TestSohuMailDetail(unittest.TestCase):
    # 前置：每条用例执行前初始化驱动和页面对象
    def setUp(self):
        self.driver = get_mail_driver()
        self.inbox = InboxPage(self.driver)
        self.detail = MailDetailPage(self.driver)

    # 【示例】UC001：邮件列表项可正常点击
    def test_UC001_mail_item_click_normal(self):
        self.inbox.wait_inbox_title_visible()  # 等待收件箱加载
        self.detail.click_mail_list_item()     # 点击邮件
        print("UC001执行通过：列表项任意位置可正常点击")

    # 【示例】UC004：返回按钮跳转回列表
    def test_UC004_back_to_list(self):
        self.inbox.wait_inbox_title_visible()
        self.detail.click_mail_list_item()     # 进入详情
        self.detail.wait_detail_page_loaded()  # 等待详情加载
        self.detail.click_back_btn()           # 点击返回
        self.inbox.wait_inbox_title_visible()  # 校验回到列表
        print("UC004执行通过：返回按钮成功跳转回列表")

    # 【示例】UC011：批量标记（长按多选+工具栏操作）
    def test_UC011_batch_mark_mail(self):
        self.inbox.wait_inbox_title_visible()
        self.inbox.long_press_mail_item()         # 长按第一封
        self.inbox.long_press_second_mail_item()  # 长按第二封追加
        self.inbox.click_multi_mark()             # 点击多选工具栏"标记"
        print("UC011执行通过：批量标记功能正常")

    # 【示例】UC027：AI输入框可激活录入
    def test_UC027_ai_input_available(self):
        self.inbox.wait_inbox_title_visible()
        self.detail.click_mail_list_item()
        self.detail.wait_detail_page_loaded()
        self.detail.click_ai_entry()              # 打开AI助手
        self.detail.click_ai_smart_reply()        # 进入智能回复
        self.detail.input_ai_text("测试AI内容")    # 输入文字
        print("UC027执行通过：AI输入框正常录入")

    # 后置：每条用例执行后关闭App
    def tearDown(self):
        self.driver.quit()

# 入口：批量执行全部用例
if __name__ == '__main__':
    unittest.main(verbosity=2)
```

**用例设计原则：**

1. 每条用例只测一个功能点，命名 `test_UCxxx_描述`
2. 通过 `print("UCxxx执行通过：...")` 输出结果，pytest-html 会自动捕获到报告中
3. `setUp/tearDown` 确保每条用例独立环境（重启 App）
4. 验收标准：32 个用例全部绿色通过

---

### 2.4 功能四：pytest 配置与 HTML 报告

```ini
# pytest.ini
[pytest]
testpaths = .
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts =
    -v                                    # 详细输出
    --html=reports/report.html            # 生成HTML报告
    --self-contained-html                 # 报告自包含（无外部依赖）
    --log-cli-level=INFO                  # 控制台日志级别
    --tb=short                            # 错误栈简略模式
    --maxfail=5                           # 失败5条后停止
```

运行命令：

```bash
# 方式1：通过 unittest 入口运行
python test_mail.py

# 方式2：通过 pytest 运行（生成HTML报告）
python -m pytest test_mail.py --html=测试报告.html --self-contained-html

# 方式3：只跑失败的用例
python -m pytest test_mail.py --lf

# 方式4：单条用例调试
python -m pytest test_mail.py::TestSohuMailDetail::test_UC001_mail_item_click_normal
```

---

## 三、实战示例

### 3.1 项目背景

**目标：** 对搜狐邮箱 Android 客户端（`com.sohu.mail.client.cordova`）的"邮件详情模块"进行自动化测试。

**覆盖功能范围（32 个用例）：**

| 模块 | 用例编号 | 测试点 |
|------|----------|--------|
| 列表交互 | UC001–UC003 | 列表点击、详情跳转、内容展示 |
| 导航控制 | UC004, UC029 | 返回按钮、层级跳转 |
| 内容查看 | UC005–UC008 | 正文加载、长内容滑动、附件预览、复制 |
| 标记操作 | UC009–UC011 | 标记按钮、状态同步、批量标记 |
| 删除操作 | UC012–UC015 | 删除按钮、无确认弹窗、分类移入与恢复 |
| 回复转发 | UC016–UC019 | 菜单弹出、编辑跳转、原内容带入、附件携带 |
| 更多菜单 | UC020–UC021 | 菜单弹出、选项点击 |
| 上下封切换 | UC022–UC025 | 上一封/下一封、边界异常处理 |
| AI 助手 | UC026–UC028 | 入口唤起、输入框、内容复制 |
| 编辑安全 | UC030 | 未保存内容返回 |
| 下拉刷新 | UC031–UC032 | 刷新触发、列表更新 |

### 3.2 完整操作流程

```mermaid
graph TD
    A[启动Appium服务] --> B[连接模拟器/设备]
    B --> C[运行测试脚本]
    C --> D[驱动层: base/sohu_mail_driver.py]
    D --> E[页面对象层: pages/]
    E --> F[测试用例层: test_mail.py]
    F --> G[生成HTML测试报告]
```

**执行步骤：**

1. **启动 Appium**：`appium`（保持终端运行）
2. **启动模拟器**：确保 `127.0.0.1:62001` 可连接
3. **安装 App**：确认搜狐邮箱已安装并登录
4. **运行测试**：`python test_mail.py`
5. **查看报告**：打开 `reports/report.html`

### 3.3 执行流程源码解读

以 UC016（回复/转发按钮点击）为例，完整流程如下：

```
test_mail.py (调用)
    ↓ self.inbox.wait_inbox_title_visible()
inbox_page.py (等待收件箱页面出现)
    ↓ self.detail.click_mail_list_item()
mail_detail.py (点击邮件条目)
    ↓ self.detail.wait_detail_page_loaded()
mail_detail.py (等待详情页标识元素出现)
    ↓ self.detail.click_reply_menu_btn()
mail_detail.py (点击回复菜单按钮，弹出子菜单)
    ↓ self.detail.click_reply_btn()
mail_detail.py (点击"回复"按钮跳转编辑页)
    ↓ self.detail.click_back_btn()
mail_detail.py (返回详情页)
    ↓ print("UC016执行通过")
    输出到控制台+HTML报告
```

### 3.4 [TIPS] WebView 元素定位技巧

搜狐邮箱是 Cordova 混合应用，页面渲染在 WebView 中，需用 XPATH 层级定位：

```python
# 锁定 WebView 容器，再定位内部元素
"//android.webkit.WebView[@text=\"搜狐邮箱\"]"
"/android.view.View/android.view.View[2]"  # 第二层容器
"/android.view.View[3]/android.view.View[3]"  # 底部工具栏第三个按钮
```

---

## 四、踩坑记录

### 坑1：长按操作不能用 click_and_hold

**现象：** 使用 `self.driver.click_and_hold(ele).perform()` 时报错。

**原因：** Appium 2.x 的 UiAutomator2 驱动不再支持 W3C Action 注入长按。

**解决：** 改用 `mobile: longClickGesture` 原生手势：

```python
def long_press_mail_item(self):
    ele = self.wait.until(EC.visibility_of_element_located(...))
    rect = ele.rect
    cx = rect['x'] + rect['width'] / 2
    cy = rect['y'] + rect['height'] / 2
    self.driver.execute_script('mobile: longClickGesture', {
        'x': cx, 'y': cy, 'duration': 1000
    })
```

### 坑2：菜单动画导致点击被吞

**现象：** 点击"回复/转发"按钮后，立即点击菜单项无效。

**原因：** 菜单弹出有动画，动画结束前菜单项不可点击。

**解决：** 点完菜单按钮后显式等待菜单项出现，失败后重试一次：

```python
def click_reply_menu_btn(self):
    try:
        self.wait.until(...).click()
        self.wait.until(EC.visibility_of_element_located(
            self.reply_item_loc))
    except Exception:
        self.wait.until(...).click()
        self.wait.until(EC.visibility_of_element_located(
            self.reply_item_loc))
```

### 坑3：`self.wait` 未在 TestCase 中定义

**现象：** 运行到 `self.wait.until(...)` 时报 `AttributeError`。

**原因：** 测试方法中直接使用 `self.wait.until(...)`，但 TestCase 没有定义 `self.wait`，它只存在于页面对象中。

**解决：** 在 `setUp` 中初始化，或改用页面对象上的 wait：

```python
def setUp(self):
    self.driver = get_mail_driver()
    self.wait = WebDriverWait(self.driver, 10)  # 加这一行
    # 或调用时用页面对象的 wait:
    # self.detail.wait.until(...)
```

### 补充提醒

- **区分详情页与多选工具栏的 XPATH 层级**：详情页工具栏是 `[3]` 系层级，收件箱长按后是多选工具栏 `[5]` 系层级，两者不能混用。当前代码已在 `inbox_page.py` 和 `mail_detail.py` 中分别维护，新增元素时注意辨别归属。

- **XPATH 路径先在 Appium Inspector 验证**：WebView 中的元素路径较长，手写时容易漏符号或索引号，建议先在 Inspector 中确认。

---

## 五、总结

### 工具优缺点

| 维度 | 评价 |
|------|------|
| 定位能力 | XPATH + UiAutomator2 覆盖所有元素，但对 WebView 页面层级依赖高，App 版本更新后 XPATH 可能断裂 |
| 手势操作 | `mobile: *Gesture` 原生手势稳定，替代 W3C Actions 方案 |
| 等待机制 | 显性等待 + 隐式等待双保险，结合 retry 策略提升稳定性 |
| 报告输出 | pytest-html 集成简单，print 内容自动捕获到报告 |
| PO 模型 | 三层分层清晰，用例与页面操作解耦，维护成本低 |

### 适用场景

- **混合应用**（Cordova/WebView）：本方案 XPATH 层级定位可复用
- **Android App 回归测试**：32 个用例覆盖核心功能点
- **CI 流水线集成**：pytest 配置 + HTML 报告可嵌入 Jenkins
- **团队协作**：PO 模型 + 中文注释，降低新人上手门槛

### 改进方向

1. 接入 Allure 报告，接入截图失败重试，提升报告可读性
2. 使用 `pytest-parallel` 多设备并行执行
3. 将 XPATH 提取到独立的元素映射文件（如 YAML/JSON），降低维护成本
4. 接入 CI（Jenkins/GitLab CI），实现每日定时回归
