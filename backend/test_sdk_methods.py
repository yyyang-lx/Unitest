import os
from dotenv import load_dotenv
from alibabacloud_imageseg20191230.client import Client
from alibabacloud_tea_openapi.models import Config

load_dotenv()

config = Config(
    access_key_id=os.getenv("ALIYUN_AK_ID"),
    access_key_secret=os.getenv("ALIYUN_AK_SECRET"),
    endpoint=os.getenv("ALIYUN_ENDPOINT", "imageseg.cn-shanghai.aliyuncs.com")
)

client = Client(config)

print("Client methods containing 'segment':")
methods = [m for m in dir(client) if 'segment' in m.lower()]
for method in sorted(methods):
    print(f"  {method}")

print("\nAll Client methods:")
methods = [m for m in dir(client) if not m.startswith('_')]
for method in sorted(methods):
    print(f"  {method}")