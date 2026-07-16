# 导入Appium核心驱动
from appium import webdriver
# 新版标准导入：直接从android包导入UiAutomator2Options类
from appium.options.android import UiAutomator2Options

# 封装获取appium驱动的公共方法，统一管理设备、App启动参数
def get_mail_driver():
    # 实例化安卓UiAutomator2配置对象
    options = UiAutomator2Options()
    # 设置系统平台名称，固定Android大小写敏感
    options.set_capability("platformName", "Android")
    # 设置模拟器安卓系统版本
    options.set_capability("appium:platformVersion", "12")
    # 设置模拟器设备标识，端口号形式
    options.set_capability("appium:deviceName", "127.0.0.1:62001")
    # 设置被测搜狐邮箱应用包名
    options.set_capability("appium:appPackage", "com.sohu.mail.client.cordova")
    # 设置合法启动页面，aapt查询到的唯一启动Activity
    options.set_capability("appium:appActivity", "org.apache.cordova.license.LicenseActivity")
    # noReset=True 保留登录、授权缓存，不每次重置App数据
    options.set_capability("appium:noReset", True)
    # 指定安卓自动化驱动引擎固定uiautomator2
    options.set_capability("appium:automationName", "uiautomator2")

    # 连接本地4723端口运行的Appium服务，传入配置对象
    driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
    # 设置全局隐式等待10秒，找不到元素持续等待超时后报错
    driver.implicitly_wait(10)
    # 返回初始化完成的驱动对象，供测试用例调用
    return driver

if __name__ == '__main__':
    # 单独调用驱动，不经过pytest框架
    driver = get_mail_driver()
    print("驱动创建成功，APP已启动")
    input("按回车关闭")
    driver.quit()