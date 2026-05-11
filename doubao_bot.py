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

class DoubaoBot:
    def __init__(self, user_data_dir=None):
        self.driver = None
        self.INPUT_XPATH = '//*[@id="input-engine-container"]/div/div[2]/div[2]/div/div/div/div'
        self.AI_RESPONSE_XPATH = '//*[@id="chat-route-main"]/main/div/div[2]/div/div[1]/div/div[1]/div/div/div[2]/div[2]/div/div/div/div/div/div/div/div[1]/div/div[1]/div'
        self.user_data_dir = user_data_dir or os.path.join(os.path.abspath(os.curdir), 'doubao_user_data')
        self.AI_RESPONSE_SELECTOR='.relative.flex-row.flex.w-full'
        self.AI_RESPONSE_COUNT_SELECTOR='#flow_chat_sidebar > div.relative.-mr-9.flow-scrollbar.min-h-0.flex-1.overflow-y-auto.pr-\[calc\(9px-var\(--scrollbar-width\)\)\] > div.flex.flex-col.flex-nowrap.gap-2 > div.flex.flex-col.gap-2'
        self.AI_RESPONSE_COUNT_XPATH = '//*[@id="flow_chat_sidebar"]/div[3]/div[2]/div[2]/div'
        self.AI_SHARE_SELECTOR='#chat-route-main > main > div > div.relative.z-30.flex-row.flex.h-\[var\(--header-height\)\].w-full.flex-none.items-center.border-b.border-b-\[var\(--dbx-line-7\)\].px-16 > div.flex-row.flex.flex-1.justify-end.gap-8 > button'
        self.AI_SHARE_COPY_SELECTOR='.semi-button-content'
        self.AI_END_CLASS='.suggest-message-list-wrapper-QLdGFg'
        self.AI_REFERENCES_SELECTOR='.entry-btn-title-v3-uM2642'
        self.MESSAGES = [
            "你好，介绍一下你自己",
            "你能做哪些事情？",
            "简单介绍一下你的功能",
            "你觉得AI会取代人类吗？"
        ]
        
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

            mainDir = os.path.abspath(os.curdir)
            chromedriver_path = os.path.join(mainDir, 'chromedriver.exe')
            
            # 创建用户数据目录来保存登录状态
            user_data_dir = os.path.join(mainDir, 'chrome_user_data')
            if not os.path.exists(user_data_dir):
                os.makedirs(user_data_dir)
            chrome_options.add_argument(f"--user-data-dir={user_data_dir}")

            print("正在启动 Chrome 浏览器...")
            
            # 关键修改在这里 ↓↓↓
            self.driver = uc.Chrome(
                driver_executable_path=chromedriver_path,
                options=chrome_options,
                use_subprocess=True   # ← 添加这一行
            )
            self.driver.get("https://www.doubao.com/")
            self.rand_sleep(3, 5)
            self.driver.maximize_window()
            
            print("✅ 豆包浏览器已成功启动")
            return True
        except Exception as e:
            print(f"启动浏览器失败: {e}")
            return False
    
    def check_conversation_count(self):
        """检查对话数量，如果达到5个则重新打开浏览器"""
        try:
            parent_element = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, self.AI_RESPONSE_COUNT_SELECTOR))
            )
            child_divs = parent_element.find_elements(By.XPATH, './div')
            count = len(child_divs)
            print(f"当前对话数量: {count}")
            
            if count >= 5:
                print("对话数量达到5个，重新打开浏览器...")
                self.quit()
                self.start_browser()
                return True
            return False
        except Exception as e:
            print(f"检查对话数量失败: {e}")
            return False

    def new_conversation(self):
        """开启新对话"""
        try:
            #self.check_conversation_count()
            new_btn = WebDriverWait(self.driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, '//div[contains(text(),"新对话")]'))
            )
            ActionChains(self.driver).move_to_element(new_btn).click().perform()
            time.sleep(1)
            print("已开启新对话")
            return True
        except:
            return False

    def human_input(self, text):
        try:
            container = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, self.INPUT_XPATH))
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
            print(f"输入失败: {e}")
            return False

    def get_latest_reply(self):
        """获取最新的AI回复"""
        try:
            # 使用CSS选择器获取所有匹配的元素，然后取最后一个
            try:
                # 等待至少有一个元素出现
                WebDriverWait(self.driver, 6).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, self.AI_RESPONSE_SELECTOR))
                )
                # 获取所有匹配的元素
                elements = self.driver.find_elements(By.CSS_SELECTOR, self.AI_RESPONSE_SELECTOR)
                if elements:
                    # 使用JavaScript获取完整文本内容（不受页面滚动影响）
                    #last_element = elements[-2]
                    last_element = elements[-1]
                    full_text = self.driver.execute_script("return arguments[0].textContent;", last_element)
                    return full_text.strip()
            except:
                pass
            return "（未能提取到回复内容）"
        except Exception as e:
            return f"获取回复失败: {str(e)}"

    def send_message(self, message: str = None, new_chat: bool = False, flag: bool = False):
        """对外主要调用方法"""
        if not self.driver:
            self.start_browser()

        if new_chat:
            self.new_conversation()

        if message is None:
            message = random.choice(self.MESSAGES)

        print(f"发送消息: {message}")
        
        if self.human_input(message):
            print("等待AI回复...")
            # 等待回复完成，支持多种检测方式
            try:
                WebDriverWait(self.driver, 30).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, self.AI_END_CLASS))
                )
                WebDriverWait(self.driver, 30).until(
                    lambda driver: len(driver.find_elements(By.CSS_SELECTOR, self.AI_END_CLASS)) > 0 or len(driver.find_elements(By.CSS_SELECTOR, self.AI_REFERENCES_SELECTOR)) > 0
                )
            except Exception as e:
                time.sleep(2)
            
            reply = self.get_latest_reply()
            print(f"豆包回复: {reply[:300]}..." if len(reply) > 300 else f"豆包回复: {reply}")
            
            # 如果flag为True，点击分享和复制按钮，然后输出粘贴板内容
            clipboard_content=None
            if flag:
                try:
                    # 点击分享按钮
                    share_button = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, self.AI_SHARE_SELECTOR))
                    )
                    ActionChains(self.driver).move_to_element(share_button).click().perform()
                    time.sleep(0.5)
                    
                    # 点击复制按钮，存在多个时选最后一个
                    copy_flag = WebDriverWait(self.driver, 5).until(
                        EC.presence_of_all_elements_located((By.CSS_SELECTOR, self.AI_SHARE_COPY_SELECTOR))
                    )
                    if copy_flag:
                        copy_buttons = self.driver.find_elements(By.CSS_SELECTOR, self.AI_SHARE_COPY_SELECTOR)
                        time.sleep(0.5)
                        ActionChains(self.driver).move_to_element(copy_buttons[2]).click().perform()
                        time.sleep(0.5)
                    else:
                        raise Exception('未找到复制按钮')
                    
                    # 获取粘贴板内容并输出
                    clipboard_content = pyperclip.paste()
                    print(f"粘贴板内容: {clipboard_content}")
                except Exception as e:
                    print(f"点击按钮或获取粘贴板内容失败: {e}")
            
            return reply, clipboard_content
        else:
            return "发送消息失败", None


    def quit(self):
        """关闭浏览器"""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
            self.driver = None