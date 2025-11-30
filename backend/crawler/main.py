from crawler.crawler import IncrementalLawCrawler

def main():
    # ------------------- CẤU HÌNH -------------------
    root_url = "https://thuvienphapluat.vn/phap-luat"
    headless = False
    max_workers = 5
    timeout = 10

    # Resume từ index nào (0-based)
    start_cat_idx = 0     # resume crawl categories từ index n
    start_page_idx = 0    # resume crawl pages từ index n
    start_doc_idx = 632     # resume crawl docs/QnAs từ index n

    # ------------------- KHỞI TẠO CRAWLER -------------------
    crawler = IncrementalLawCrawler(
        headless=headless,
        max_workers=max_workers,
        timeout=timeout
    )

    # ------------------- STEP 1: Crawl categories -------------------
    # categories = crawler.crawl_categories(root_url)
    # print(f"[INFO] Total categories: {len(categories)}")

    # # ------------------- STEP 2: Crawl pages -------------------
    # pages = crawler.crawl_pages(start_cat_idx=start_cat_idx)
    # print(f"[INFO] Total pages collected: {len(pages)}")

    # ------------------- STEP 3: Crawl doc links -------------------
    # docs = crawler.crawl_docs(start_page_idx=start_page_idx)
    # print(f"[INFO] Total doc links collected: {len(docs)}")

    # ------------------- STEP 4: Crawl QnAs -------------------
    crawler.crawl_qnas(start_doc_idx=start_doc_idx)
    print(f"[INFO] Crawl finished. All QnAs saved to results/QnAs.json")

if __name__ == "__main__":
    main()
