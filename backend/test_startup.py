import os
from dotenv import load_dotenv

# 测试加载环境变量
try:
    load_dotenv()
    print("OK: 环境变量加载成功")
    
    ak_id = os.getenv("ALIYUN_AK_ID")
    ak_secret = os.getenv("ALIYUN_AK_SECRET")
    
    if ak_id and ak_secret:
        print("OK: ALIYUN_AK_ID is set: " + ak_id[:4] + "...")
        print("OK: ALIYUN_AK_SECRET is set: " + ak_secret[:4] + "...")
    else:
        print("ERROR: ALIYUN_AK_ID or ALIYUN_AK_SECRET not set")
        
except Exception as e:
    print("ERROR: 环境变量加载失败: " + str(e))

# 测试导入模块
try:
    from engines.aliyun import AliyunImageSeg
    print("OK: 成功导入 AliyunImageSeg")
except Exception as e:
    print("ERROR: 导入 AliyunImageSeg 失败: " + str(e))

# 测试初始化阿里云引擎
try:
    seg_engine = AliyunImageSeg()
    print("OK: AliyunImageSeg 初始化成功")
    if seg_engine.client:
        print("OK: Client is initialized")
    else:
        print("WARNING: Client is not initialized")
except Exception as e:
    print("ERROR: AliyunImageSeg 初始化失败: " + str(e))