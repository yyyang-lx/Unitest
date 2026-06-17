import requests
from PIL import Image
import io

def create_test_image():
    img = Image.new('RGB', (200, 200), color=(255, 100, 100))
    buffer = io.BytesIO()
    img.save(buffer, format='JPEG')
    buffer.seek(0)
    return buffer

def test_frontend_proxy():
    print("Testing frontend proxy to backend API...")
    
    test_image = create_test_image()
    
    try:
        files = {'file': ('test.jpg', test_image, 'image/jpeg')}
        data = {'segment_type': 'skin'}
        
        response = requests.post('http://localhost:5173/api/segment', files=files, data=data)
        
        print(f"Status code: {response.status_code}")
        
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
    test_frontend_proxy()
