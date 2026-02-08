import time
import random
import os
import shutil
from faker import Faker
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.service import Service as EdgeService
from webdriver_manager.microsoft import EdgeChromiumDriverManager

# ================= CONFIG =================
MIN_TYPE_DELAY = 0.005
MAX_TYPE_DELAY = 0.015

CYAN, YELLOW, GREEN, MAGENTA, WHITE, RED, RESET, BOLD = \
"\033[96m", "\033[93m", "\033[92m", "\033[95m", "\033[97m", "\033[91m", "\033[0m", "\033[1m"


# ================= UTILS =================
def wait_page_loaded(driver, timeout=15):
    WebDriverWait(driver, timeout).until(
        lambda d: d.execute_script("return document.readyState") == "complete"
    )


def print_header():
    os.system('cls' if os.name == 'nt' else 'clear')
    bing_art = r"""
  ██████╗ ██╗███╗   ██╗ ██████╗ 
  ██╔══██╗██║████╗  ██║██╔════╝ 
  ██████╔╝██║██╔██╗ ██║██║  ███╗
  ██╔══██╗██║██║╚██╗██║██║   ██║
  ██████╔╝██║██║ ╚████║╚██████╔╝
  ╚═════╝ ╚═╝╚═╝  ╚═══╝ ╚═════╝ """
    print(f"{CYAN}{BOLD}{bing_art}{RESET}")
    print(f"{BOLD}{WHITE} Mode: {YELLOW}HYBRID (PC + MOBILE){RESET} | {BOLD}{WHITE}Speed: {GREEN}80 WPM{RESET}\n")


def find_edge_path():
    path = shutil.which("msedge")
    if path:
        return path

    default_paths = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        os.path.expanduser(r"~\AppData\Local\Microsoft\Edge\Application\msedge.exe")
    ]

    for p in default_paths:
        if os.path.exists(p):
            return p

    return None


def type_human_like(element, text):
    for char in text:
        element.send_keys(char)
        time.sleep(random.uniform(MIN_TYPE_DELAY, MAX_TYPE_DELAY))


# ================= KEYWORDS =================
def generate_faker_keywords(n=50, filename='keywords.txt'):
    print(f"{YELLOW}[*] Đang tạo {n} từ khóa bằng Faker...{RESET}")
    fake = Faker()
    keywords = set()

    while len(keywords) < n:
        choice = random.randint(1, 3)
        if choice == 1:
            kw = fake.sentence(nb_words=3).replace(".", "")
        elif choice == 2:
            kw = f"{fake.word()} {fake.job()}"
        else:
            kw = f"{fake.company()} research"

        kw = kw.replace("\n", " ").strip()
        keywords.add(kw)

    keywords_list = list(keywords)

    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write("\n".join(keywords_list))

        print(f"{GREEN}[OK] Đã lưu keywords vào {filename}{RESET}\n")
        return keywords_list

    except Exception as e:
        print(f"{RED}[!] Lỗi ghi file keywords: {e}{RESET}")
        return []


# ================= DRIVER =================
def get_driver(edge_path, is_mobile=False):
    options = webdriver.EdgeOptions()
    options.binary_location = edge_path
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option(
        'excludeSwitches', ['enable-logging', 'enable-automation']
    )

    if is_mobile:
        mobile_ua = (
            "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) "
            "AppleWebKit/605.1.15 (KHTML, like Gecko) "
            "Version/16.0 Mobile Safari/604.1"
        )
        options.add_argument(f"user-agent={mobile_ua}")
        options.add_argument("--window-size=390,844")

    try:
        service = EdgeService(EdgeChromiumDriverManager().install())
    except Exception as e:
        print(f"{RED}[!] Không tải được EdgeDriver tự động: {e}{RESET}")
        print(f"{YELLOW}[!] Thử dùng EdgeDriver hệ thống...{RESET}")
        service = EdgeService()

    driver = webdriver.Edge(service=service, options=options)
    return driver


# ================= AUTOMATION =================
def perform_search_session(driver, keywords, mode_name):
    wait = WebDriverWait(driver, 15)
    print(f"{MAGENTA}>>> ĐANG CHẠY CHẾ ĐỘ: {mode_name}{RESET}")

    try:
        driver.get("https://www.bing.com")
        wait_page_loaded(driver)

        for i, word in enumerate(keywords, start=1):
            print(f"{CYAN}[{mode_name}][{i}/{len(keywords)}]{RESET} Searching: {BOLD}{word}{RESET}")

            try:
                try:
                    search_box = wait.until(
                        EC.element_to_be_clickable((By.ID, "sb_form_q"))
                    )
                except:
                    search_box = wait.until(
                        EC.element_to_be_clickable((By.NAME, "q"))
                    )

                search_box.click()
                search_box.clear()
                type_human_like(search_box, word)
                search_box.send_keys(Keys.ENTER)

                time.sleep(random.randint(5, 10))

                driver.get("https://www.bing.com")
                wait_page_loaded(driver)

            except Exception as e:
                print(f"{RED}[!] Lỗi khi search '{word}': {e}{RESET}")
                driver.get("https://www.bing.com")
                wait_page_loaded(driver)

    except Exception as e:
        print(f"{RED}[!] Lỗi phiên {mode_name}: {e}{RESET}")

    finally:
        driver.quit()
        print(f"{GREEN}[OK] Hoàn thành {mode_name}.{RESET}\n")


# ================= MAIN =================
def run_tool():
    print_header()

    all_keywords = generate_faker_keywords(50)
    if not all_keywords:
        return

    edge_path = find_edge_path()
    if not edge_path:
        print(f"{RED}[!] Không tìm thấy Microsoft Edge.{RESET}")
        return

    pc_keywords = all_keywords[:30]
    mobile_keywords = all_keywords[30:50]

    if pc_keywords:
        driver_pc = get_driver(edge_path, is_mobile=False)
        perform_search_session(driver_pc, pc_keywords, "PC_DESKTOP")

    time.sleep(3)

    if mobile_keywords:
        driver_mobile = get_driver(edge_path, is_mobile=True)
        perform_search_session(driver_mobile, mobile_keywords, "MOBILE_IPHONE")

    print(f"{BOLD}{GREEN}[SUCCESS] ĐÃ CHẠY XONG TOÀN BỘ QUY TRÌNH.{RESET}")

    try:
        with open('keywords.txt', 'w') as f:
            pass
        print(f"{GREEN}[OK] Đã xóa nội dung keywords.txt{RESET}")
    except Exception as e:
        print(f"{RED}[!] Lỗi xóa keywords.txt: {e}{RESET}")


if __name__ == "__main__":
    run_tool()
