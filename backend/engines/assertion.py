import io
from PIL import Image


class AssertionEngine:
    def __init__(self):
        self.TIME_LIMIT = 3.0
        self.AI_SCORE_THRESHOLD = 7.0
        self.SUCCESS_RATE_THRESHOLD = 100.0
    
    def assert_available(self, status_code):
        result = status_code == 200
        return {
            'name': '可用',
            'pass': result,
            'actual': status_code,
            'expected': 200,
            'message': '接口返回状态码正常' if result else f'接口返回异常状态码 {status_code}'
        }
    
    def assert_fast(self, response_time):
        result = response_time < self.TIME_LIMIT
        return {
            'name': '快',
            'pass': result,
            'actual': f'{response_time:.2f}s',
            'expected': f'<{self.TIME_LIMIT}s',
            'message': '接口响应速度达标' if result else f'接口响应超时，耗时 {response_time:.2f}s'
        }
    
    def assert_accurate(self, image_base64):
        try:
            import base64
            image_bytes = base64.b64decode(image_base64)
            image = Image.open(io.BytesIO(image_bytes))
            is_png = image.format == 'PNG'
            return {
                'name': '准',
                'pass': is_png,
                'actual': image.format,
                'expected': 'PNG',
                'message': '返回图像格式正确' if is_png else f'返回图像格式错误，应为PNG，实际为{image.format}'
            }
        except Exception as e:
            return {
                'name': '准',
                'pass': False,
                'actual': str(e),
                'expected': 'PNG',
                'message': f'图像解析失败: {str(e)}'
            }
    
    def assert_stable(self, success_count, total_count=10):
        success_rate = (success_count / total_count) * 100
        result = success_rate >= self.SUCCESS_RATE_THRESHOLD
        return {
            'name': '稳',
            'pass': result,
            'actual': f'{success_rate:.1f}%',
            'expected': f'>={self.SUCCESS_RATE_THRESHOLD}%',
            'message': f'连续调用成功率达标 ({success_count}/{total_count})' if result else f'连续调用成功率不足 ({success_count}/{total_count})'
        }
    
    def assert_correct(self, ai_score):
        result = ai_score >= self.AI_SCORE_THRESHOLD
        return {
            'name': '对',
            'pass': result,
            'actual': ai_score,
            'expected': f'>={self.AI_SCORE_THRESHOLD}',
            'message': 'AI评分达标' if result else f'AI评分不足，得分为 {ai_score}'
        }
    
    def run_all_assertions(self, status_code, response_time, image_base64, success_count, ai_score, total_count=10):
        assertions = [
            self.assert_available(status_code),
            self.assert_fast(response_time),
            self.assert_accurate(image_base64),
            self.assert_stable(success_count, total_count),
            self.assert_correct(ai_score)
        ]
        overall_pass = all(a['pass'] for a in assertions)
        return {
            'assertions': assertions,
            'overall_pass': overall_pass,
            'summary': f'五维度断言: {sum(1 for a in assertions if a["pass"])}/5 通过'
        }