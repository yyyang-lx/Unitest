import os
import httpx
import base64
from dotenv import load_dotenv

load_dotenv()


class AIScoreEngine:
    def __init__(self):
        self.api_key = os.getenv("AI_API_KEY")
        self.model = os.getenv("AI_MODEL", "qwen3-vl-plus")
        self.base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
    
    def score_image(self, image_base64):
        if not self.api_key:
            return {
                'score': 0,
                'feedback': 'AI评分已禁用',
                'error': True
            }
        
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            image_data_uri = f'data:image/png;base64,{image_base64}'
            
            payload = {
                'model': self.model,
                'messages': [
                    {
                        'role': 'user',
                        'content': [
                            {
                                'type': 'image_url',
                                'image_url': {
                                    'url': image_data_uri
                                }
                            },
                            {
                                'type': 'text',
                                'text': '请对这张抠图结果进行评分，评分范围1-10分。请分析：1)主体是否完整保留 2)背景是否干净去除 3)边缘是否平滑。请返回JSON格式，包含score(数字)和feedback(详细评估原因)'
                            }
                        ]
                    }
                ],
                'max_tokens': 1024
            }
            
            response = httpx.post(self.base_url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            if 'choices' in result and len(result['choices']) > 0:
                text = result['choices'][0]['message']['content']
                text = text.strip()
                
                import json
                try:
                    if text.startswith('```json'):
                        text = text[7:-3].strip()
                    elif text.startswith('```'):
                        text = text[3:-3].strip()
                    
                    json_result = json.loads(text)
                    if 'score' in json_result and 'feedback' in json_result:
                        return {
                            'score': int(json_result['score']),
                            'feedback': json_result['feedback'],
                            'error': False
                        }
                except json.JSONDecodeError:
                    pass
                
                import re
                score_match = re.search(r'score.*?(\d+)', text)
                score = int(score_match.group(1)) if score_match else 5
                return {
                    'score': score,
                    'feedback': text,
                    'error': False
                }
            else:
                return {
                    'score': 5,
                    'feedback': 'AI返回格式异常',
                    'error': True
                }
        
        except Exception as e:
            error_msg = str(e).encode('utf-8', errors='replace').decode('utf-8')
            return {
                'score': 0,
                'feedback': f'AI评分失败: {error_msg}',
                'error': True
            }
    
    def analyze_segmentation(self, original_image, result_image):
        if not self.api_key:
            return {
                'score': 0,
                'feedback': 'AI评分已禁用',
                'error': True
            }
        
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            original_data_uri = f'data:image/png;base64,{original_image}'
            result_data_uri = f'data:image/png;base64,{result_image}'
            
            payload = {
                'model': self.model,
                'messages': [
                    {
                        'role': 'user',
                        'content': [
                            {
                                'type': 'image_url',
                                'image_url': {
                                    'url': original_data_uri
                                }
                            },
                            {
                                'type': 'image_url',
                                'image_url': {
                                    'url': result_data_uri
                                }
                            },
                            {
                                'type': 'text',
                                'text': '左侧是原图，右侧是抠图结果。请对抠图质量进行评分(1-10分)，评估维度：1)主体完整性 2)背景去除干净度 3)边缘平滑度 4)整体效果。请返回JSON格式，包含score(数字)和feedback(详细评估原因)'
                            }
                        ]
                    }
                ],
                'max_tokens': 1024
            }
            
            response = httpx.post(self.base_url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            if 'choices' in result and len(result['choices']) > 0:
                text = result['choices'][0]['message']['content']
                text = text.strip()
                
                import json
                try:
                    if text.startswith('```json'):
                        text = text[7:-3].strip()
                    elif text.startswith('```'):
                        text = text[3:-3].strip()
                    
                    json_result = json.loads(text)
                    if 'score' in json_result and 'feedback' in json_result:
                        return {
                            'score': int(json_result['score']),
                            'feedback': json_result['feedback'],
                            'error': False
                        }
                except json.JSONDecodeError:
                    pass
                
                import re
                score_match = re.search(r'score.*?(\d+)', text)
                score = int(score_match.group(1)) if score_match else 5
                return {
                    'score': score,
                    'feedback': text,
                    'error': False
                }
            else:
                return {
                    'score': 5,
                    'feedback': 'AI返回格式异常',
                    'error': True
                }
        
        except Exception as e:
            error_msg = str(e).encode('utf-8', errors='replace').decode('utf-8')
            return {
                'score': 0,
                'feedback': f'AI分析失败: {error_msg}',
                'error': True
            }
