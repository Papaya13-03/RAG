from typing import List, Dict
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import json
import os
import time
import random
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')

class IncrementalLawCrawler:
    def __init__(self, headless: bool = True, driver_path: str = None, timeout: int = 10, max_workers: int = 3):
        self.headless = headless
        self.driver_path = driver_path
        self.timeout = timeout
        self.max_workers = max_workers
        self.results_dir = "results"
        os.makedirs(self.results_dir, exist_ok=True)

        self.categories_file = os.path.join(self.results_dir, "categories.json")
        self.pages_file = os.path.join(self.results_dir, "category_pages.json")
        self.docs_file = os.path.join(self.results_dir, "doc_links.json")
        self.qnas_file = os.path.join(self.results_dir, "QnAs.json")

    # ------------------- DRIVER -------------------
    def _create_driver(self):
        options = Options()
        if self.headless:
            options.add_argument("--headless")
            options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        service = Service(self.driver_path) if self.driver_path else Service(ChromeDriverManager().install())
        return webdriver.Chrome(service=service, options=options)

    # ------------------- UTILS -------------------
    def save_json(self, data, filename):
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        logger.info(f"Saved {len(data)} items to {filename}")

    def load_json(self, filename):
        if os.path.exists(filename):
            with open(filename, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

    def append_unique(self, data, filename):
        arr = self.load_json(filename)
        changed = False
        for item in data:
            if item not in arr:
                arr.append(item)
                changed = True
        if changed:
            self.save_json(arr, filename)
        return arr

    def random_delay(self):
        time.sleep(random.uniform(3, 6))  # delay nhỏ hơn để crawl nhanh hơn

    # ------------------- CRAWL -------------------
    def crawl_categories(self, root_url: str):
        categories = self.load_json(self.categories_file)
        if categories:
            logger.info(f"[Categories] Loaded {len(categories)} from file.")
            return categories

        logger.info(f"[Categories] Crawling categories from {root_url}...")
        driver = self._create_driver()
        driver.get(root_url)
        wait = WebDriverWait(driver, self.timeout)
        elements = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".ulnewsfieldsbottom a")))
        categories = [el.get_attribute("href") for el in elements if el.get_attribute("href")]
        driver.quit()

        self.save_json(categories, self.categories_file)
        logger.info(f"[Categories] Found {len(categories)} categories.")
        return categories

    def crawl_pages(self, start_cat_idx: int = 0):
        categories = self.load_json(self.categories_file)
        if not categories:
            raise RuntimeError("No categories found. Run crawl_categories() first.")

        pages_all = set(self.load_json(self.pages_file))

        def process_category(cat_idx, cat_url):
            logger.info(f"[Pages] Crawling category {cat_idx+1}/{len(categories)}: {cat_url}")
            driver = self._create_driver()
            driver.get(cat_url)
            self.random_delay()
            page_links = driver.find_elements(By.CSS_SELECTOR, "a.page-link[aria-label]")
            page_numbers = set()
            for pl in page_links:
                try:
                    page_numbers.add(int(pl.get_attribute("aria-label")))
                except:
                    continue
            max_page = max(page_numbers) if page_numbers else 1
            base_url = cat_url.split("?")[0]
            pages = [f"{base_url}?page={p}" for p in range(1, max_page + 1)]
            driver.quit()
            logger.info(f"[Pages] Found {len(pages)} pages in category {cat_idx+1}")
            return pages

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {executor.submit(process_category, i, categories[i]): i for i in range(start_cat_idx, len(categories))}
            for future in as_completed(futures):
                pages = future.result()
                for page in pages:
                    pages_all.add(page)
                self.save_json(list(pages_all), self.pages_file)

        logger.info(f"[Pages] Total pages collected: {len(pages_all)}")
        return list(pages_all)

    def crawl_docs(self, start_page_idx: int = 0):
        pages = self.load_json(self.pages_file)
        if not pages:
            raise RuntimeError("No pages found. Run crawl_pages() first.")

        docs_all = set(self.load_json(self.docs_file))

        def process_page(page_idx, page_url):
            logger.info(f"[Docs] Crawling page {page_idx+1}/{len(pages)}: {page_url}")
            driver = self._create_driver()
            driver.get(page_url)
            self.random_delay()
            wait = WebDriverWait(driver, self.timeout)
            doc_elements = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".news-card")))
            doc_links = []
            for el in doc_elements:
                if len(el.find_elements(By.XPATH, "./*")) == 4:
                    a_tag = el.find_element(By.CSS_SELECTOR, "a")
                    href = a_tag.get_attribute("href")
                    if href and href.strip() and not href.startswith("javascript"):
                        doc_links.append(href)
            driver.quit()
            logger.info(f"[Docs] Found {len(doc_links)} docs in page {page_idx+1}")
            return doc_links

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {executor.submit(process_page, i, pages[i]): i for i in range(start_page_idx, len(pages))}
            for future in as_completed(futures):
                doc_links = future.result()
                for doc in doc_links:
                    docs_all.add(doc)
                self.save_json(list(docs_all), self.docs_file)

        logger.info(f"[Docs] Total docs collected: {len(docs_all)}")
        return list(docs_all)

    def crawl_qnas(self, start_doc_idx: int = 0):
        docs = self.load_json(self.docs_file)
        if not docs:
            raise RuntimeError("No docs found. Run crawl_docs() first.")

        qnas_all = self.load_json(self.qnas_file)

        def process_doc(doc_idx, doc_url):
            if any(qa["url"] == doc_url for qa in qnas_all):
                logger.info(f"[QnA] Already exists: {doc_url}")
                return
            logger.info(f"[QnA] Crawling doc {doc_idx+1}/{len(docs)}: {doc_url}")
            driver = self._create_driver()
            wait = WebDriverWait(driver, self.timeout)
            retries = 3
            while retries > 0:
                try:
                    self.random_delay()
                    driver.get(doc_url)
                    title_el = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "header h1.h3.fw-bold.title")))
                    content_el = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "#news-content")))
                    qa = {"question": title_el.text.strip(), "answer": content_el.text.strip(), "url": doc_url}
                    self.append_unique([qa], self.qnas_file)
                    driver.quit()
                    return
                except Exception as e:
                    retries -= 1
                    logger.warning(f"[QnA] Retry {3 - retries}/3 for {doc_url}: {e}")
                    time.sleep(random.uniform(3, 6))
            driver.quit()
            logger.error(f"[QnA] Failed to crawl {doc_url}")

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {executor.submit(process_doc, i, docs[i]): i for i in range(start_doc_idx, len(docs))}
            for future in as_completed(futures):
                future.result()

        logger.info(f"[QnA] Finished crawling QnAs. Total: {len(self.load_json(self.qnas_file))}")
