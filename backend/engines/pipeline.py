import json
import time
import base64
import io
from PIL import Image, ImageFilter, ImageEnhance
from .aliyun import AliyunImageSeg


class PipelineEngine:
    def __init__(self):
        self.seg_engine = AliyunImageSeg()
        self.available_steps = {
            'seg': {'name': '服饰分割', 'description': '对图片进行服饰分割', 'icon': 'User'},
            'skin': {'name': '通用分割', 'description': '通用图像分割', 'icon': 'Palette'},
            'resize': {'name': '缩放', 'description': '调整图片尺寸', 'icon': 'ZoomIn', 'params': {'width': 512, 'height': 512}},
            'blur': {'name': '模糊', 'description': '对图片进行模糊处理', 'icon': 'Blur', 'params': {'radius': 5}},
            'grayscale': {'name': '灰度', 'description': '将图片转为灰度', 'icon': 'Image'},
            'flip': {'name': '翻转', 'description': '水平或垂直翻转图片', 'icon': 'RotateCcw', 'params': {'direction': 'horizontal'}},
            'brightness': {'name': '亮度', 'description': '调整图片亮度', 'icon': 'Sunny', 'params': {'factor': 1.0}},
            'contrast': {'name': '对比度', 'description': '调整图片对比度', 'icon': 'Contrast', 'params': {'factor': 1.0}},
        }
    
    def decode_image(self, image_data):
        if isinstance(image_data, str):
            return base64.b64decode(image_data)
        return image_data
    
    def encode_image(self, image_bytes):
        return base64.b64encode(image_bytes).decode('utf-8')
    
    def run_step_segment(self, image_bytes, params=None):
        step_type = params.get('segment_type', 'seg') if params else 'seg'
        result, code = self.seg_engine.run_segment(image_bytes, step_type)
        return result, code
    
    def run_step_resize(self, image_bytes, params=None):
        try:
            width = params.get('width', 512) if params else 512
            height = params.get('height', 512) if params else 512
            
            img = Image.open(io.BytesIO(image_bytes))
            img = img.resize((width, height), Image.LANCZOS)
            
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            return self.encode_image(buffer.getvalue()), 200
        except Exception as e:
            return None, str(e)
    
    def run_step_blur(self, image_bytes, params=None):
        try:
            radius = params.get('radius', 5) if params else 5
            
            img = Image.open(io.BytesIO(image_bytes))
            img = img.filter(ImageFilter.GaussianBlur(radius=radius))
            
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            return self.encode_image(buffer.getvalue()), 200
        except Exception as e:
            return None, str(e)
    
    def run_step_grayscale(self, image_bytes, params=None):
        try:
            img = Image.open(io.BytesIO(image_bytes))
            img = img.convert('L')
            
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            return self.encode_image(buffer.getvalue()), 200
        except Exception as e:
            return None, str(e)
    
    def run_step_flip(self, image_bytes, params=None):
        try:
            direction = params.get('direction', 'horizontal') if params else 'horizontal'
            
            img = Image.open(io.BytesIO(image_bytes))
            if direction == 'horizontal':
                img = img.transpose(Image.FLIP_LEFT_RIGHT)
            else:
                img = img.transpose(Image.FLIP_TOP_BOTTOM)
            
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            return self.encode_image(buffer.getvalue()), 200
        except Exception as e:
            return None, str(e)
    
    def run_step_brightness(self, image_bytes, params=None):
        try:
            factor = params.get('factor', 1.0) if params else 1.0
            
            img = Image.open(io.BytesIO(image_bytes))
            enhancer = ImageEnhance.Brightness(img)
            img = enhancer.enhance(factor)
            
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            return self.encode_image(buffer.getvalue()), 200
        except Exception as e:
            return None, str(e)
    
    def run_step_contrast(self, image_bytes, params=None):
        try:
            factor = params.get('factor', 1.0) if params else 1.0
            
            img = Image.open(io.BytesIO(image_bytes))
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(factor)
            
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            return self.encode_image(buffer.getvalue()), 200
        except Exception as e:
            return None, str(e)
    
    def run_step(self, image_bytes, step_type, params=None):
        start_time = time.time()
        result = None
        code = None
        
        handlers = {
            'seg': lambda img: self.run_step_segment(img, {'segment_type': 'seg'}),
            'skin': lambda img: self.run_step_segment(img, {'segment_type': 'skin'}),
            'resize': lambda img: self.run_step_resize(img, params),
            'blur': lambda img: self.run_step_blur(img, params),
            'grayscale': lambda img: self.run_step_grayscale(img, params),
            'flip': lambda img: self.run_step_flip(img, params),
            'brightness': lambda img: self.run_step_brightness(img, params),
            'contrast': lambda img: self.run_step_contrast(img, params),
        }
        
        handler = handlers.get(step_type)
        if handler:
            result, code = handler(image_bytes)
        
        response_time = time.time() - start_time
        
        if result is None:
            return {
                'success': False,
                'step_type': step_type,
                'step_name': self.available_steps.get(step_type, {}).get('name', step_type),
                'result_image': None,
                'response_time': response_time,
                'error': code
            }
        
        return {
            'success': True,
            'step_type': step_type,
            'step_name': self.available_steps.get(step_type, {}).get('name', step_type),
            'result_image': result,
            'response_time': response_time,
            'status_code': code if isinstance(code, int) else 200,
            'params': params
        }
    
    def run_pipeline(self, initial_image, steps):
        pipeline_results = []
        current_image = self.decode_image(initial_image)
        total_time = 0
        execution_log = []
        
        for step_idx, step_config in enumerate(steps):
            if isinstance(step_config, str):
                step_type = step_config
                params = None
            elif isinstance(step_config, dict):
                step_type = step_config.get('type', step_config.get('step_type', 'seg'))
                params = step_config.get('params', None)
            else:
                step_type = 'seg'
                params = None
            
            execution_log.append(f"Executing step {step_idx + 1}: {step_type}")
            step_result = self.run_step(current_image, step_type, params)
            pipeline_results.append(step_result)
            total_time += step_result['response_time']
            
            if step_result['success']:
                execution_log.append(f"Step {step_idx + 1} completed in {step_result['response_time']:.2f}s")
                current_image = self.decode_image(step_result['result_image'])
            else:
                execution_log.append(f"Step {step_idx + 1} failed: {step_result['error']}")
                break
        
        final_image = None
        if pipeline_results and pipeline_results[-1]['success']:
            final_image = pipeline_results[-1]['result_image']
        
        return {
            'steps': pipeline_results,
            'final_image': final_image,
            'total_time': total_time,
            'success': all(s['success'] for s in pipeline_results),
            'execution_log': execution_log,
            'step_count': len(steps),
            'completed_count': len([s for s in pipeline_results if s['success']])
        }
    
    def get_available_steps(self):
        return [
            {
                'type': step_type,
                'name': info['name'],
                'description': info['description'],
                'icon': info['icon'],
                'params': info.get('params', None)
            }
            for step_type, info in self.available_steps.items()
        ]
    
    def save_pipeline_config(self, db, name, steps):
        from db import create_pipeline
        pipeline_data = {
            'name': name,
            'steps': json.dumps(steps)
        }
        return create_pipeline(db, pipeline_data)
    
    def load_pipeline_config(self, db, pipeline_id):
        from db import get_pipeline
        pipeline = get_pipeline(db, pipeline_id)
        if pipeline:
            return {
                'id': pipeline.id,
                'name': pipeline.name,
                'steps': json.loads(pipeline.steps)
            }
        return None
    
    def list_pipelines(self, db):
        from db import get_all_pipelines
        pipelines = get_all_pipelines(db)
        return [{
            'id': p.id,
            'name': p.name,
            'steps': json.loads(p.steps),
            'step_count': len(json.loads(p.steps)),
            'created_at': p.created_at
        } for p in pipelines]