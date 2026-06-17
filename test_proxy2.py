import requests
from PIL import Image
import io

def create_test_image():
    img = Image.new('RGB', (200, 200), color=(255, 100, 100))
    buffer = io.BytesIO()
    img.save(buffer, format='JPEG')
    buffer.seek(0)
    return buffer

def test_frontend_proxy_with_browser_headers():
    print("Testing frontend proxy with browser-like headers...")
    
    test_image = create_test_image()
    
    try:
        files = {'file': ('test.jpg', test_image, 'image/jpeg')}
        data = {'segment_type': 'skin'}
        
        headers = {
            'Accept': 'application/json, text/plain, */*',
            'Origin': 'http://localhost:5173',
            'Referer': 'http://localhost:5173/',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        
        response = requests.post('http://localhost:5173/api/segment', files=files, data=data, headers=headers)
        
        print(f"Status code: {response.status_code}")
        print(f"Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            result = response.json()
            print("SUCCESS!")
            print(f"Response keys: {list(result.keys())}")
            print(f"Response time: {result.get('response_time', 'N/A'):.2f}s")
        else:
            print(f"ERROR: {response.text}")
            
    except Exception as e:
        print(f"Request failed: {str(e)}")

if __name__ == "__main__":
    test_frontend_proxy_with_browser_headers()
