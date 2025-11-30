

import os
from dotenv import load_dotenv

load_dotenv()

app_config = {
    "crawler_root_url": os.getenv("CRAWLER_ROOT_URL")
}