import os
import base64
import logging
import io
from alibabacloud_imageseg20191230.client import Client
from alibabacloud_imageseg20191230.models import SegmentBodyAdvanceRequest
from alibabacloud_imageseg20191230.models import SegmentCommonImageAdvanceRequest
from alibabacloud_imageseg20191230.models import SegmentClothAdvanceRequest
from alibabacloud_tea_openapi.models import Config
from alibabacloud_tea_util.models import RuntimeOptions
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AliyunImageSeg:
    def __init__(self):
        self.access_key_id = os.getenv("ALIYUN_AK_ID") or os.environ.get('ALIBABA_CLOUD_ACCESS_KEY_ID')
        self.access_key_secret = os.getenv("ALIYUN_AK_SECRET") or os.environ.get('ALIBABA_CLOUD_ACCESS_KEY_SECRET')
        self.endpoint = os.getenv("ALIYUN_ENDPOINT", "imageseg.cn-shanghai.aliyuncs.com")
        self.region_id = os.getenv("ALIYUN_REGION_ID", "cn-shanghai")
        self.mock_mode = os.getenv("MOCK_MODE", "false").lower() == "true"
        
        logger.info(f"Initializing AliyunImageSeg - Mock Mode: {self.mock_mode}")
        
        if not self.mock_mode:
            if not self.access_key_id or not self.access_key_secret:
                logger.warning("ALIYUN_AK_ID or ALIYUN_AK_SECRET not set!")
            
            try:
                self.config = Config(
                    access_key_id=self.access_key_id,
                    access_key_secret=self.access_key_secret,
                    endpoint=self.endpoint,
                    region_id=self.region_id
                )
                self.client = Client(self.config)
                self.runtime = RuntimeOptions()
                self.runtime.connect_timeout = 30000
                self.runtime.read_timeout = 60000
                logger.info("AliyunImageSeg client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize AliyunImageSeg client: {str(e)}")
                self.client = None
        else:
            logger.info("Running in Mock mode - no real API calls")
            self.client = None
    
    def create_mock_segment_result(self, image_bytes):
        logger.info("Generating mock segmentation result")
        try:
            from PIL import Image
            import io
            
            img = Image.open(io.BytesIO(image_bytes))
            width, height = img.size
            
            result_img = Image.new('RGBA', (width, height), (255, 255, 255, 0))
            
            for x in range(width):
                for y in range(height):
                    if x < width // 2:
                        result_img.putpixel((x, y), (255, 0, 0, 128))
                    else:
                        result_img.putpixel((x, y), (0, 0, 0, 0))
            
            buffer = io.BytesIO()
            result_img.save(buffer, format='PNG')
            return base64.b64encode(buffer.getvalue()).decode('utf-8')
        except Exception as e:
            logger.error(f"Mock image generation failed: {str(e)}")
            return base64.b64encode(image_bytes).decode('utf-8')
    
    def segment_body(self, image_bytes):
        if self.mock_mode:
            return self.create_mock_segment_result(image_bytes), 200
            
        if not self.client:
            return None, "Client not initialized - check ALIYUN_AK_ID and ALIYUN_AK_SECRET"
        
        try:
            logger.info("Starting segment_body_advance request")
            
            request = SegmentBodyAdvanceRequest()
            request.image_urlobject = io.BytesIO(image_bytes)
            request.return_form = 'whiteBK'
            
            response = self.client.segment_body_advance(request, self.runtime)
            
            logger.info(f"Response type: {type(response)}")
            logger.info(f"Response attributes: {dir(response)}")
            
            if isinstance(response, dict):
                logger.info(f"Response is dict: {response}")
                if 'Code' in response and response['Code'] != '200':
                    error_msg = f"API Error {response.get('Code', 'Unknown')}: {response.get('Message', 'Unknown error')}"
                    logger.error(error_msg)
                    return None, error_msg
                if 'Data' in response and 'Image' in response['Data']:
                    logger.info("segment_body_advance request successful")
                    return response['Data']['Image'], 200
            
            if hasattr(response, '_data'):
                logger.info(f"Response _data: {response._data}")
                if isinstance(response._data, dict):
                    if 'Code' in response._data and response._data['Code'] != '200':
                        error_msg = f"API Error {response._data.get('Code', 'Unknown')}: {response._data.get('Message', 'Unknown error')}"
                        logger.error(error_msg)
                        return None, error_msg
                    if 'Data' in response._data and 'Image' in response._data['Data']:
                        logger.info("segment_body_advance request successful")
                        return response._data['Data']['Image'], 200
            
            if hasattr(response, 'body'):
                body = response.body
                logger.info(f"Response body type: {type(body)}")
                logger.info(f"Response body dir: {dir(body)}")
                logger.info(f"Response body str: {str(body)[:500]}")
                
                if isinstance(body, dict):
                    if 'Code' in body and body['Code'] != '200':
                        error_msg = f"API Error {body.get('Code', 'Unknown')}: {body.get('Message', 'Unknown error')}"
                        logger.error(error_msg)
                        return None, error_msg
                    if 'Data' in body and 'Image' in body['Data']:
                        logger.info("segment_body_advance request successful")
                        return body['Data']['Image'], 200
                
                if hasattr(body, '_data'):
                    body_data = body._data
                    logger.info(f"Body _data: {body_data}")
                    if isinstance(body_data, dict):
                        if 'Code' in body_data and body_data['Code'] != '200':
                            error_msg = f"API Error {body_data.get('Code', 'Unknown')}: {body_data.get('Message', 'Unknown error')}"
                            logger.error(error_msg)
                            return None, error_msg
                        if 'Data' in body_data and 'Image' in body_data['Data']:
                            logger.info("segment_body_advance request successful")
                            return body_data['Data']['Image'], 200
                    elif 'Message' in str(body_data):
                        error_msg = f"API Error: {str(body_data)}"
                        logger.error(error_msg)
                        return None, error_msg
                
                if hasattr(body, 'data'):
                    data = body.data
                    logger.info(f"Data object: {data}")
                    if hasattr(data, 'image'):
                        logger.info("segment_body_advance request successful")
                        return data.image, getattr(body, 'code', 200)
                    elif hasattr(data, 'Image'):
                        logger.info("segment_body_advance request successful")
                        return data.Image, getattr(body, 'code', 200)
                else:
                    error_msg = f"Response body has no data field: {str(body)[:500]}"
                    logger.error(error_msg)
                    return None, error_msg
            else:
                error_msg = f"Response has no body attribute. Response: {str(response)[:500]}"
                logger.error(error_msg)
                return None, error_msg
                
        except Exception as e:
            error_msg = f"segment_body failed: {str(e)}"
            logger.error(error_msg)
            return None, error_msg
    
    def segment_common(self, image_bytes):
        if self.mock_mode:
            return self.create_mock_segment_result(image_bytes), 200
            
        if not self.client:
            return None, "Client not initialized - check ALIYUN_AK_ID and ALIYUN_AK_SECRET"
        
        try:
            logger.info("Starting segment_common_image_advance request")
            
            request = SegmentCommonImageAdvanceRequest()
            request.image_urlobject = io.BytesIO(image_bytes)
            
            response = self.client.segment_common_image_advance(request, self.runtime)
            logger.info(f"Response type: {type(response)}")
            logger.info(f"Response dir: {dir(response)}")
            logger.info(f"Response content: {str(response)[:500]}")
            
            if isinstance(response, dict):
                logger.info(f"Response is dict: {response}")
                if 'Code' in response and response['Code'] != '200':
                    error_msg = f"API Error {response.get('Code', 'Unknown')}: {response.get('Message', 'Unknown error')}"
                    logger.error(error_msg)
                    return None, error_msg
                if 'Data' in response and 'Image' in response['Data']:
                    logger.info("segment_common_image_advance request successful")
                    return response['Data']['Image'], 200
            
            if hasattr(response, '_data'):
                logger.info(f"Response _data: {response._data}")
                if isinstance(response._data, dict):
                    if 'Code' in response._data and response._data['Code'] != '200':
                        error_msg = f"API Error {response._data.get('Code', 'Unknown')}: {response._data.get('Message', 'Unknown error')}"
                        logger.error(error_msg)
                        return None, error_msg
                    if 'Data' in response._data and 'Image' in response._data['Data']:
                        logger.info("segment_common_image_advance request successful")
                        return response._data['Data']['Image'], 200
            
            if hasattr(response, 'data'):
                data = response.data
                logger.info(f"Data: {data}")
                if hasattr(data, 'image'):
                    logger.info("segment_common_image_advance request successful")
                    return data.image, 200
                elif hasattr(data, 'image_url') or hasattr(data, 'ImageURL'):
                    image_url = getattr(data, 'image_url', None) or getattr(data, 'ImageURL', None)
                    logger.info(f"Got image URL: {image_url}")
                    try:
                        import httpx
                        image_response = httpx.get(image_url, timeout=30)
                        image_response.raise_for_status()
                        image_base64 = base64.b64encode(image_response.content).decode('utf-8')
                        logger.info("Downloaded image from URL successfully")
                        return image_base64, 200
                    except Exception as e:
                        error_msg = f"Failed to download image: {str(e)}"
                        logger.error(error_msg)
                        return None, error_msg
                else:
                    error_msg = f"Response data has no image field: {data}"
                    logger.error(error_msg)
                    return None, error_msg
            elif hasattr(response, 'body'):
                body = response.body
                logger.info(f"Response body: {body}")
                
                if isinstance(body, dict):
                    if 'Code' in body and body['Code'] != '200':
                        error_msg = f"API Error {body.get('Code', 'Unknown')}: {body.get('Message', 'Unknown error')}"
                        logger.error(error_msg)
                        return None, error_msg
                    if 'Data' in body and 'Image' in body['Data']:
                        logger.info("segment_common_image_advance request successful")
                        return body['Data']['Image'], 200
                
                if hasattr(body, '_data'):
                    body_data = body._data
                    if isinstance(body_data, dict):
                        if 'Code' in body_data and body_data['Code'] != '200':
                            error_msg = f"API Error {body_data.get('Code', 'Unknown')}: {body_data.get('Message', 'Unknown error')}"
                            logger.error(error_msg)
                            return None, error_msg
                        if 'Data' in body_data and 'Image' in body_data['Data']:
                            logger.info("segment_common_image_advance request successful")
                            return body_data['Data']['Image'], 200
                
                if hasattr(body, 'data'):
                    data = body.data
                    logger.info(f"Data: {data}")
                    if hasattr(data, 'image'):
                        logger.info("segment_common_image_advance request successful")
                        return data.image, body.code if hasattr(body, 'code') else 200
                    elif hasattr(data, 'image_url') or hasattr(data, 'ImageURL'):
                        image_url = getattr(data, 'image_url', None) or getattr(data, 'ImageURL', None)
                        logger.info(f"Got image URL: {image_url}")
                        try:
                            import httpx
                            image_response = httpx.get(image_url, timeout=30)
                            image_response.raise_for_status()
                            image_base64 = base64.b64encode(image_response.content).decode('utf-8')
                            logger.info("Downloaded image from URL successfully")
                            return image_base64, body.code if hasattr(body, 'code') else 200
                        except Exception as e:
                            error_msg = f"Failed to download image: {str(e)}"
                            logger.error(error_msg)
                            return None, error_msg
                    else:
                        error_msg = f"Response data has no image field: {data}"
                        logger.error(error_msg)
                        return None, error_msg
                else:
                    error_msg = f"Response body has no data field: {str(body)[:500]}"
                    logger.error(error_msg)
                    return None, error_msg
            else:
                error_msg = f"No body or data in response: {str(response)[:500]}"
                logger.error(error_msg)
                return None, error_msg
                
        except Exception as e:
            error_msg = f"segment_common_image failed: {str(e)}"
            logger.error(error_msg)
            return None, error_msg
    
    def segment_cloth(self, image_bytes):
        if self.mock_mode:
            return self.create_mock_segment_result(image_bytes), 200
            
        if not self.client:
            return None, "Client not initialized - check ALIYUN_AK_ID and ALIYUN_AK_SECRET"
        
        try:
            logger.info("Starting segment_cloth_advance request")
            
            request = SegmentClothAdvanceRequest()
            request.image_urlobject = io.BytesIO(image_bytes)
            
            response = self.client.segment_cloth_advance(request, self.runtime)
            logger.info(f"Response type: {type(response)}")
            logger.info(f"Response dir: {dir(response)}")
            logger.info(f"Response content: {str(response)[:500]}")
            
            data_dict = None
            
            if isinstance(response, dict):
                data_dict = response
            elif hasattr(response, '_data') and isinstance(response._data, dict):
                data_dict = response._data
            elif hasattr(response, 'body'):
                body = response.body
                if isinstance(body, dict):
                    data_dict = body
                elif hasattr(body, '_data') and isinstance(body._data, dict):
                    data_dict = body._data
            elif hasattr(response, '__dict__'):
                response_dict = response.__dict__
                if 'body' in response_dict and isinstance(response_dict['body'], dict):
                    data_dict = response_dict['body']
                elif '_data' in response_dict and isinstance(response_dict['_data'], dict):
                    data_dict = response_dict['_data']
                elif isinstance(response_dict, dict):
                    data_dict = response_dict
            
            if data_dict is None:
                import ast
                response_str = str(response)
                try:
                    data_dict = ast.literal_eval(response_str)
                    logger.info("Successfully parsed response string to dict")
                except:
                    pass
            
            if data_dict is not None and isinstance(data_dict, dict):
                logger.info(f"Extracted data_dict keys: {list(data_dict.keys())}")
                
                if 'Code' in data_dict and data_dict['Code'] != '200':
                    error_msg = f"API Error {data_dict.get('Code', 'Unknown')}: {data_dict.get('Message', 'Unknown error')}"
                    logger.error(error_msg)
                    return None, error_msg
                
                data_key = 'Data' if 'Data' in data_dict else 'data'
                if data_key in data_dict:
                    data = data_dict[data_key]
                    logger.info(f"Data content: {str(data)[:300]}")
                    logger.info(f"Data type: {type(data)}")
                    
                    data_dict = None
                    if isinstance(data, dict):
                        data_dict = data
                    elif hasattr(data, 'to_map'):
                        data_dict = data.to_map()
                        logger.info(f"Converted to map: {str(data_dict)[:300]}")
                    elif hasattr(data, '__dict__'):
                        data_dict = data.__dict__
                        logger.info(f"Using __dict__: {str(data_dict)[:300]}")
                    
                    if data_dict is not None and isinstance(data_dict, dict):
                        if 'Image' in data_dict:
                            logger.info("segment_cloth_advance request successful")
                            return data_dict['Image'], 200
                        elif 'ImageURL' in data_dict:
                            image_url = data_dict['ImageURL']
                            logger.info(f"Got image URL: {image_url}")
                            try:
                                import httpx
                                image_response = httpx.get(image_url, timeout=30)
                                image_response.raise_for_status()
                                image_base64 = base64.b64encode(image_response.content).decode('utf-8')
                                logger.info("Downloaded image from URL successfully")
                                return image_base64, 200
                            except Exception as e:
                                error_msg = f"Failed to download image: {str(e)}"
                                logger.error(error_msg)
                                return None, error_msg
                        elif 'Elements' in data_dict:
                            elements = data_dict['Elements']
                            logger.info(f"Elements type: {type(elements)}")
                            if isinstance(elements, list) and len(elements) > 0:
                                for element in elements:
                                    logger.info(f"Element type: {type(element)}, content: {str(element)[:100]}")
                                    elem_dict = None
                                    if isinstance(element, dict):
                                        elem_dict = element
                                    elif hasattr(element, 'to_map'):
                                        elem_dict = element.to_map()
                                    elif hasattr(element, '__dict__'):
                                        elem_dict = element.__dict__
                                    
                                    if elem_dict and isinstance(elem_dict, dict) and 'ImageURL' in elem_dict and elem_dict['ImageURL']:
                                        image_url = elem_dict['ImageURL']
                                        logger.info(f"Got image URL from Elements: {image_url}")
                                        try:
                                            import httpx
                                            image_response = httpx.get(image_url, timeout=30)
                                            image_response.raise_for_status()
                                            image_base64 = base64.b64encode(image_response.content).decode('utf-8')
                                            logger.info("Downloaded image from URL successfully")
                                            return image_base64, 200
                                        except Exception as e:
                                            error_msg = f"Failed to download image: {str(e)}"
                                            logger.error(error_msg)
                                            return None, error_msg
            
            error_msg = f"Response has no body attribute. Response: {str(response)[:500]}"
            logger.error(error_msg)
            return None, error_msg
                
        except Exception as e:
            error_msg = f"segment_cloth failed: {str(e)}"
            logger.error(error_msg)
            return None, error_msg

    def run_segment(self, image_bytes, segment_type='seg'):
        logger.info(f"Running segment with type: {segment_type}")
        if segment_type == 'skin':
            return self.segment_common(image_bytes)
        else:
            return self.segment_cloth(image_bytes)