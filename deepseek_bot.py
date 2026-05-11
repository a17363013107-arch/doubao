from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
import undetected_chromedriver as uc
import time
import random
import os
import pyperclip


class DeepseekBot:
    def __init__(self,
                 url: str = "https://chat.deepseek.com",
                 user_data_dir: str = None,
                 chromedriver_path: str = None):
        self.driver = None
        self.url = url
        self.INPUT_SELECTOR = '._27c9245.ds-scroll-area.ds-scroll-area--show-on-focus-within.d96f2d2a'
        self.AI_RESPONSE_SELECTOR = '.ds-markdown.ds-assistant-message-main-content'
        self.AI_END_SELECTOR = '.ds-flex._965abe9._54866f7'
        self.NEW_CHAT_XPATH = '//*[@id="root"]/div/div/div[2]/div[1]/div/div[2]/span'
        self.SHARE_BUTTON_SELECTOR = '.db183363.ds-icon-button.ds-icon-button--m.ds-icon-button--sizing-container'
        self.COPY_BUTTON_SELECTOR = '.ds-atom-button.ds-basic-button.ds-basic-button--primary'
        self.CLOSE_COPY_BUTTON_SELECTOR = '.ds-modal-content__close.ds-icon-button.ds-icon-button--m.ds-icon-button--sizing-icon'
        self.user_data_dir = user_data_dir or os.path.join(os.path.abspath(os.curdir), 'deepseek_user_data')
        self.chromedriver_path = chromedriver_path or os.path.join(os.path.abspath(os.curdir), 'chromedriver.exe')

        self.start_browser()

    def rand_sleep(self, lo=1.5, hi=3.5):
        time.sleep(random.uniform(lo, hi))

    def start_browser(self):
        try:
            chrome_options = Options()
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_argument(f"--user-data-dir={self.user_data_dir}")

            chrome_options.add_argument("--disable-background-timer-throttling")
            chrome_options.add_argument("--disable-renderer-backgrounding")
            chrome_options.add_argument("--disable-backgrounding-occluded-windows")

            if not os.path.exists(self.user_data_dir):
                os.makedirs(self.user_data_dir, exist_ok=True)

            print(f"正在启动 Deepseek 浏览器，URL={self.url} ...")
            self.driver = uc.Chrome(
                driver_executable_path=self.chromedriver_path,
                options=chrome_options,
                use_subprocess=True
            )
            self.driver.get(self.url)
            self.rand_sleep(3, 5)
            self.driver.maximize_window()

            print("✅ Deepseek 浏览器已成功启动")
            return True
        except Exception as e:
            print(f"启动 Deepseek 浏览器失败: {e}")
            self.driver = None
            return False

    def new_conversation(self):
        try:
            new_btn = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, self.NEW_CHAT_XPATH))
            )
            ActionChains(self.driver).move_to_element(new_btn).click().perform()
            self.rand_sleep(1.5, 3)
            print("已开启 Deepseek 新对话")
            return True
        except Exception as e:
            print(f"无法开启新对话: {e}")
            return False

    def human_input(self, text):
        try:
            container = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, self.INPUT_SELECTOR))
            )

            # 先尝试找到真正的可编辑元素
            editable = None
            for selector in ["textarea", "input", "[contenteditable='true']"]:
                try:
                    editable = container.find_element(By.CSS_SELECTOR, selector)
                    break
                except Exception:
                    continue
            if editable is None:
                editable = container

            editable.click()
            time.sleep(0.1)

            try:
                editable.clear()
            except Exception:
                pass

            # 逐字符输入，处理换行
            actions = ActionChains(self.driver)
            for char in text:
                if char == '\n':
                    actions.key_down(Keys.SHIFT).send_keys(Keys.RETURN).key_up(Keys.SHIFT)
                else:
                    actions.send_keys(char)
            actions.perform()
            time.sleep(0.1)

            # 如果是 contenteditable 元素，额外触发事件
            if editable.get_attribute("contenteditable") == "true":
                self.driver.execute_script("""
                    arguments[0].dispatchEvent(new InputEvent('input', {bubbles: true}));
                    arguments[0].dispatchEvent(new Event('change', {bubbles: true}));
                """, editable)

            editable.send_keys(Keys.RETURN)
            return True
        except Exception as e:
            print(f"Deepseek 输入失败: {e}")
            return False

    def get_latest_reply(self):
        try:
            WebDriverWait(self.driver, 5).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, self.AI_RESPONSE_SELECTOR))
            )
            elements = self.driver.find_elements(By.CSS_SELECTOR, self.AI_RESPONSE_SELECTOR)
            if not elements:
                return "（未能提取到 Deepseek 回复内容）"

            last_element = elements[-1]
            full_text = self.driver.execute_script("return arguments[0].textContent;", last_element)
            return full_text.strip()
        except Exception as e:
            return f"获取 Deepseek 回复失败: {e}"

    def send_message(self, message: str = None, new_chat: bool = False, flag: bool = False):
        if not self.driver:
            if not self.start_browser():
                return "启动浏览器失败", None

        if new_chat:
            self.new_conversation()

        if message is None:
            message = random.choice(self.MESSAGES)

        print(f"发送消息: {message}")
        if not self.human_input(message):
            return "发送消息失败", None

        print("等待 Deepseek 回复...")
        try:
            WebDriverWait(self.driver, 60).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, self.AI_END_SELECTOR))
            )
        except Exception:
            self.rand_sleep(2, 4)

        reply = self.get_latest_reply()
        print(f"Deepseek 回复: {reply[:300]}..." if len(reply) > 300 else f"Deepseek 回复: {reply}")

        clipboard_content = None
        if flag and self.SHARE_BUTTON_SELECTOR and self.COPY_BUTTON_SELECTOR:
            try:
                share_buttons = self.driver.find_elements(By.CSS_SELECTOR, self.SHARE_BUTTON_SELECTOR)
                time.sleep(random.uniform(0.5, 1.0))
                ActionChains(self.driver).move_to_element(share_buttons[-1]).click().perform()
                time.sleep(1)

                copy_buttons = self.driver.find_elements(By.CSS_SELECTOR, self.COPY_BUTTON_SELECTOR)
                if copy_buttons:
                    ActionChains(self.driver).move_to_element(copy_buttons[-1]).click().perform()
                    self.rand_sleep(0.5, 1)
                    
                    copy_button2 = self.driver.find_elements(By.CSS_SELECTOR, self.COPY_BUTTON_SELECTOR)[-1]
                    copy_button2.click()
                    self.rand_sleep(0.5, 1)
                    clipboard_content = pyperclip.paste()
                    print(f"粘贴板内容: {clipboard_content}")
                    close_button=self.driver.find_element(By.CSS_SELECTOR, self.CLOSE_COPY_BUTTON_SELECTOR)
                    close_button.click()
                    self.rand_sleep(0.5, 1)
                else:
                    print("未找到 Deepseek 复制按钮")
            except Exception as e:
                print(f"Deepseek 分享/复制失败: {e}")

        return reply, clipboard_content

    def quit(self):
        if self.driver:
            try:
                self.driver.quit()
            except Exception:
                pass
            self.driver = None
