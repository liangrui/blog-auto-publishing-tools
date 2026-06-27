"""
批量把 content_dir 下的所有 markdown 文章自动发布到 CSDN。
非交互式：无需手动选择文件和平台，依次发布每一篇。

前置条件（在 Windows 本机执行）：
1. 已安装依赖: pip install -r requirements.txt
2. chromedriver 路径已在 config/common.yaml 的 service_location 配好
3. Chrome 以调试模式启动: chrome --remote-debugging-port=9222
4. 该 Chrome 中已登录 CSDN
"""

import os
import time
import traceback

import selenium
from selenium import webdriver

from publisher.csdn_publisher import csdn_publisher
from utils.file_utils import list_all_files
from utils.yaml_file_utils import read_common


def build_driver(common_config):
    driver_type = common_config['driver_type']
    if driver_type == 'chrome':
        service = selenium.webdriver.chrome.service.Service(common_config['service_location'])
        debugger_address = common_config['debugger_address']
        options = selenium.webdriver.chrome.options.Options()
        options.page_load_strategy = 'normal'
        options.add_experimental_option('debuggerAddress', debugger_address)
        return webdriver.Chrome(service=service, options=options)
    elif driver_type == 'firefox':
        service = selenium.webdriver.firefox.service.Service(
            common_config['service_location'],
            service_args=['--marionette-port', '2828', '--connect-existing'])
        options = selenium.webdriver.firefox.options.Options()
        options.page_load_strategy = 'normal'
        return webdriver.Firefox(service=service, options=options)
    raise ValueError(f"不支持的 driver_type: {driver_type}")


def main():
    common_config = read_common()
    content_dir = common_config['content_dir']

    if not os.path.isdir(content_dir):
        print(f"[错误] content_dir 目录不存在: {content_dir}")
        print("请检查 config/common.yaml 中的 content_dir 配置。")
        return

    # 递归读取目录下所有 .md 文件
    file_list = list_all_files(content_dir, ".md")
    if not file_list:
        print(f"[提示] 目录中没有找到 .md 文件: {content_dir}")
        return

    print(f"共发现 {len(file_list)} 篇文章，准备批量发布到 CSDN：")
    for i, f in enumerate(file_list, 1):
        print(f"  {i}. {os.path.basename(f)}")

    driver = build_driver(common_config)
    driver.implicitly_wait(10)

    success, failed = [], []
    for i, file_path in enumerate(file_list, 1):
        print("\n" + "=" * 60)
        print(f"[{i}/{len(file_list)}] 正在发布: {os.path.basename(file_path)}")
        print("=" * 60)
        try:
            csdn_publisher(driver, content=file_path)
            success.append(file_path)
            print(f"[成功] {os.path.basename(file_path)}")
        except Exception as e:
            failed.append((file_path, str(e)))
            print(f"[失败] {os.path.basename(file_path)}")
            traceback.print_exc()
        # 每篇之间间隔，避免被风控
        if i < len(file_list):
            time.sleep(5)

    # 不关闭浏览器进程，仅退出 driver 控制
    try:
        driver.quit()
    except Exception:
        pass

    print("\n" + "#" * 60)
    print(f"发布完成：成功 {len(success)} 篇，失败 {len(failed)} 篇")
    if failed:
        print("失败列表：")
        for f, err in failed:
            print(f"  - {os.path.basename(f)}: {err}")
    print("#" * 60)


if __name__ == '__main__':
    main()
