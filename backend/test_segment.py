import os
import sys
from dotenv import load_dotenv
from engines.aliyun import AliyunImageSeg

# 设置路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

load_dotenv()

# 测试分割功能
def test_segment():
    print("Testing Aliyun Image Segmentation API...")
    
    # 初始化引擎
    seg_engine = AliyunImageSeg()
    
    if not seg_engine.client:
        print("ERROR: Client not initialized")
        return
    
    # 读取测试图片
    test_image_path = "test_image.jpg"
    
    if not os.path.exists(test_image_path):
        print(f"ERROR: Test image not found at {test_image_path}")
        print("Please create a test image or modify this script")
        return
    
    with open(test_image_path, 'rb') as f:
        image_bytes = f.read()
    
    print(f"Image size: {len(image_bytes)} bytes")
    
    # 测试服饰分割
    print("\nTesting segment_body...")
    result, code = seg_engine.segment_body(image_bytes)
    
    if result:
        print(f"SUCCESS: Got result, length: {len(result)}")
        print(f"Code: {code}")
    else:
        print(f"FAILED: {code}")

if __name__ == "__main__":
    test_segment()