import os
import sys
import requests

# 设置路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 测试API
def test_api():
    print("Testing API /api/segment...")
    
    # 检查测试图片是否存在
    test_image_path = "test.jpg"
    
    if not os.path.exists(test_image_path):
        print(f"ERROR: Test image not found at {test_image_path}")
        print("Please add a test image file named 'test.jpg' to the backend directory")
        return
    
    # 读取测试图片
    with open(test_image_path, 'rb') as f:
        files = {'file': f}
        data = {'segment_type': 'seg'}
        
        try:
            print("Sending request to http://localhost:8000/api/segment...")
            response = requests.post('http://localhost:8000/api/segment', files=files, data=data)
            
            print(f"Status code: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print("SUCCESS!")
                print(f"Response keys: {list(result.keys())}")
                print(f"Response time: {result.get('response_time', 'N/A'):.2f}s")
                print(f"AI Score: {result.get('ai_score', 'N/A')}")
            else:
                print(f"ERROR: {response.text}")
                
        except Exception as e:
            print(f"Request failed: {str(e)}")

if __name__ == "__main__":
    test_api()