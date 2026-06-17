import os
import sys
import requests
from PIL import Image, ImageDraw
import io

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def create_test_image():
    print("Creating test image...")
    img = Image.new('RGB', (300, 300), color=(255, 255, 255))
    draw = ImageDraw.Draw(img)
    
    # Draw a simple shape
    draw.rectangle((50, 50, 250, 250), fill=(255, 100, 100), outline=(0, 0, 0))
    
    buffer = io.BytesIO()
    img.save(buffer, format='JPEG')
    buffer.seek(0)
    return buffer

def test_api():
    print("Testing API /api/segment with skin type...")
    
    test_image = create_test_image()
    
    try:
        print("Sending request to http://localhost:8000/api/segment...")
        files = {'file': ('test.jpg', test_image, 'image/jpeg')}
        data = {'segment_type': 'skin'}  # 使用通用分割
        
        response = requests.post('http://localhost:8000/api/segment', files=files, data=data)
        
        print(f"Status code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("SUCCESS!")
            print(f"Response keys: {list(result.keys())}")
            print(f"Response time: {result.get('response_time', 'N/A'):.2f}s")
            print(f"AI Score: {result.get('ai_score', 'N/A')}")
            print(f"Feedback: {result.get('ai_feedback', 'N/A')}")
        else:
            print(f"ERROR: {response.text}")
            
    except Exception as e:
        print(f"Request failed: {str(e)}")

if __name__ == "__main__":
    test_api()
