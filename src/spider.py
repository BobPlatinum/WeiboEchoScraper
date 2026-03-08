"""
spider.py
爬虫核心逻辑
"""
from playwright.sync_api import sync_playwright, Page
from config import BASE_URL, HEADLESS, DEFAULT_TIMEOUT, AUTH_STATE_PATH, current_selectors
from models import ContentRecord
from utils import random_sleep, parse_int, clean_text
import time

class Spider:
    def __init__(self, logger):
        self.logger = logger
        self.selectors = current_selectors

    def start(self, pipeline):
        """
        启动爬虫流程
        """
        with sync_playwright() as p:
            # 启动浏览器
            browser = p.chromium.launch(headless=HEADLESS, args=["--disable-blink-features=AutomationControlled"])

            # 创建上下文（加载登录态如果存在）
            context_options = {
                "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
            if AUTH_STATE_PATH.exists():
                context_options["storage_state"] = str(AUTH_STATE_PATH)
                self.logger.info(f"加载登录态：{AUTH_STATE_PATH}")

            context = browser.new_context(**context_options)
            page = context.new_page()
            page.set_default_timeout(DEFAULT_TIMEOUT)

            try:
                self._run_crawl_loop(page, pipeline)
            except Exception as e:
                self.logger.error(f"发生未捕获异常: {e}")
                # 截图保留现场
                page.screenshot(path="logs/error_screenshot.png")
            finally:
                # 退出前保存新的Cookies/Storage
                try:
                    context.storage_state(path=str(AUTH_STATE_PATH))
                    self.logger.info("登录态已更新保存")
                except:
                    pass
                browser.close()

    def _run_crawl_loop(self, page: Page, pipeline):
        """
        仅仅是示例流程。
        针对微博搜索页：
        1. 访问搜索链接
        2. 循环翻页
        3. 提取每页数据
        """
        self.logger.info(f"访问页面: {BASE_URL}")
        try:
            page.goto(BASE_URL, wait_until="domcontentloaded")
        except Exception as e:
            self.logger.error(f"访问失败: {e}")
            return

        # 检测是否有手动登录需求
        # 如果是微博，可能需要扫码登录
        if "login" in page.url or "passport" in page.url:
            self.logger.warning("检测到登录页，请在浏览器中手动完成登录...")
            # 等待用户手动登录，直到url变化或超时
            # 这是一个简单的等待逻辑，你可以按回车继续
            print(">>> 请在打开的浏览器中完成登录，完成后回车继续...")
            input()

        # 采集循环
        while not pipeline.is_target_reached():
            self.logger.info("开始解析当前页...")

            # 等待列表加载
            try:
                page.wait_for_selector(self.selectors.card_container, timeout=10000)
            except:
                self.logger.warning("未找到内容列表，可能需要验证码或已无数据")
                random_sleep()
                # 再次检测是否需要人工介入
                if "验证" in page.title() or "Verify" in page.title():
                     print(">>> 检测到验证码，请手动处理后回车...")
                     input()
                else:
                    break

            cards = page.locator(self.selectors.card_container).all()
            self.logger.info(f"当前页发现 {len(cards)} 个条目")

            for card in cards:
                if pipeline.is_target_reached():
                    break

                try:
                    item = self._extract_one_card(card)
                    if item:
                        pipeline.process(item)
                except Exception as e:
                    # 单个解析失败不影响整体
                    # self.logger.debug(f"解析单条失败: {e}")
                    pass

            if pipeline.is_target_reached():
                break

            # 翻页
            if not self._turn_page(page):
                self.logger.info("无法翻页或已是最后一页，停止。")
                break

            random_sleep(1, 3)

    def _extract_one_card(self, card) -> ContentRecord:
        """
        从卡片元素中提取数据。
        注意：这里的 selector 必须与 config.py 中的匹配。
        """
        # 提取正文
        content = clean_text(card.locator(self.selectors.content_text).first.inner_text())

        # 提取用户名
        username = clean_text(card.locator(self.selectors.user_name).first.inner_text())

        # 提取时间
        publish_time = clean_text(card.locator(self.selectors.publish_time).first.inner_text())

        # 提取链接 (处理相对路径)
        try:
            url_suffix = card.locator(self.selectors.publish_time).first.get_attribute("href")
            if url_suffix:
                if url_suffix.startswith("http"):
                    url = url_suffix
                else:
                    url = f"https:{url_suffix}" if url_suffix.startswith("//") else f"https://s.weibo.com{url_suffix}"
            else:
                url = f"unknown_{hash(content)}"
        except:
            url = f"unknown_{hash(content)}"

        # 提取互动数 (这是一个模糊处理，真实场景需要精确解析 "转发 10", "评论 20")
        interaction_text = card.locator(self.selectors.interaction_area).first.inner_text()

        # 改进：提取所有数字并求和，而不是只取第一个数字
        # 这样 "转发 5 评论 2 赞 25" = 32，更容易达标
        import re
        all_nums = re.findall(r'\d+', interaction_text)
        interactions = sum(int(n) for n in all_nums) if all_nums else 0

        # 假设 reply_count 包含在 interactions 文本里，或者单独处理
        # 简单起见，把解析到的最大的数字当作互动值

        return ContentRecord(
            username=username,
            publish_time=publish_time,
            content=content,
            interactions=interactions,
            reply_count=0, # 具体逻辑需细化
            url=url,
            type="post"
        )

    def _turn_page(self, page: Page) -> bool:
        """
        翻页逻辑
        """
        try:
            next_btn = page.locator(self.selectors.next_page).first
            if next_btn.is_visible():
                next_btn.click()
                return True
        except:
            pass
        return False

