from fastapi import FastAPI, File, UploadFile, Depends, Query, HTTPException, Form, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from dotenv import load_dotenv
import base64
import json
import time
from datetime import datetime

from db import get_db, create_test_record, get_all_test_records, count_test_records, delete_test_record
from engines.aliyun import AliyunImageSeg
from engines.assertion import AssertionEngine
from engines.pipeline import PipelineEngine
from engines.ai_score import AIScoreEngine

load_dotenv()

app = FastAPI(
    title="UniTest",
    description="图像接口测试框架",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

seg_engine = AliyunImageSeg()
assertion_engine = AssertionEngine()
pipeline_engine = PipelineEngine()
ai_score_engine = AIScoreEngine()


@app.get("/health")
async def health_check():
    return {"status": "ok", "message": "UniTest API is running"}


@app.post("/api/segment")
async def segment_image(
    file: UploadFile = File(...),
    segment_type: str = Form("seg"),
    db: Session = Depends(get_db)
):
    image_bytes = await file.read()
    
    start_time = time.time()
    result_base64, code = seg_engine.run_segment(image_bytes, segment_type)
    response_time = time.time() - start_time
    
    if result_base64 is None:
        raise HTTPException(status_code=500, detail=f"分割失败: {code}")
    
    ai_result = ai_score_engine.score_image(result_base64)
    
    assertions = assertion_engine.run_all_assertions(
        status_code=code if isinstance(code, int) else 200,
        response_time=response_time,
        image_base64=result_base64,
        success_count=1,
        ai_score=ai_result['score'],
        total_count=1
    )
    
    test_record = create_test_record(db, {
        "task_name": f"单次分割_{segment_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        "original_image": base64.b64encode(image_bytes).decode('utf-8'),
        "result_image": result_base64,
        "status_code": code if isinstance(code, int) else 200,
        "response_time": response_time,
        "is_png": True,
        "success_rate": 100.0,
        "ai_score": ai_result['score'],
        "ai_feedback": ai_result['feedback'],
        "assert_result": json.dumps(assertions),
        "pipeline_name": ""
    })
    
    return {
        "original_image": base64.b64encode(image_bytes).decode('utf-8'),
        "result_image": result_base64,
        "segment_type": segment_type,
        "response_time": response_time,
        "ai_score": ai_result['score'],
        "ai_feedback": ai_result['feedback'],
        "assertions": assertions,
        "record_id": test_record.id
    }


@app.post("/api/batch-test")
async def batch_test(
    file: UploadFile = File(...),
    segment_type: str = Form("seg"),
    repeat_count: int = Form(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    image_bytes = await file.read()
    
    results = []
    success_count = 0
    
    for i in range(repeat_count):
        start_time = time.time()
        result_base64, code = seg_engine.run_segment(image_bytes, segment_type)
        response_time = time.time() - start_time
        
        if result_base64 is not None:
            success_count += 1
            ai_result = ai_score_engine.score_image(result_base64)
            results.append({
                "iteration": i + 1,
                "success": True,
                "response_time": response_time,
                "ai_score": ai_result['score']
            })
        else:
            results.append({
                "iteration": i + 1,
                "success": False,
                "error": str(code)
            })
    
    avg_response_time = sum(r.get('response_time', 0) for r in results if r['success']) / max(success_count, 1)
    success_rate = (success_count / repeat_count) * 100
    
    final_result = None
    if success_count > 0:
        final_result, _ = seg_engine.run_segment(image_bytes, segment_type)
    
    assertions = assertion_engine.run_all_assertions(
        status_code=200,
        response_time=avg_response_time,
        image_base64=final_result or "",
        success_count=success_count,
        ai_score=results[0].get('ai_score', 0) if results else 0,
        total_count=repeat_count
    )
    
    test_record = create_test_record(db, {
        "task_name": f"批量测试_{segment_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        "original_image": base64.b64encode(image_bytes).decode('utf-8'),
        "result_image": final_result,
        "status_code": 200,
        "response_time": avg_response_time,
        "is_png": True,
        "success_rate": success_rate,
        "ai_score": results[0].get('ai_score', 0) if results else 0,
        "ai_feedback": "",
        "assert_result": json.dumps(assertions),
        "pipeline_name": ""
    })
    
    return {
        "results": results,
        "success_count": success_count,
        "total_count": repeat_count,
        "success_rate": success_rate,
        "avg_response_time": avg_response_time,
        "assertions": assertions,
        "record_id": test_record.id,
        "final_image": final_result
    }


@app.get("/api/pipeline/steps")
async def get_pipeline_steps():
    return pipeline_engine.get_available_steps()


@app.post("/api/pipeline/run")
async def run_pipeline(
    file: UploadFile = File(...),
    steps: str = Form("seg"),
    db: Session = Depends(get_db)
):
    image_bytes = await file.read()
    
    try:
        step_list = json.loads(steps)
    except:
        step_list = steps.split(',')
    
    result = pipeline_engine.run_pipeline(image_bytes, step_list)
    
    if result['final_image']:
        ai_result = ai_score_engine.score_image(result['final_image'])
    else:
        ai_result = {'score': 0, 'feedback': '无有效结果', 'error': True}
    
    assertions = assertion_engine.run_all_assertions(
        status_code=200 if result['success'] else 500,
        response_time=result['total_time'],
        image_base64=result['final_image'] if result['final_image'] else "",
        success_count=len([s for s in result['steps'] if s['success']]),
        ai_score=ai_result['score']
    )
    
    step_names = [s['type'] if isinstance(s, dict) else s for s in step_list]
    
    test_record = create_test_record(db, {
        "task_name": f"流水线测试_{'-'.join(step_names)}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        "original_image": base64.b64encode(image_bytes).decode('utf-8'),
        "result_image": result['final_image'] if result['final_image'] else None,
        "status_code": 200 if result['success'] else 500,
        "response_time": result['total_time'],
        "is_png": True,
        "success_rate": (len([s for s in result['steps'] if s['success']]) / len(step_list)) * 100,
        "ai_score": ai_result['score'],
        "ai_feedback": ai_result['feedback'],
        "assert_result": json.dumps(assertions),
        "pipeline_name": '-'.join(step_names)
    })
    
    return {
        "steps": result['steps'],
        "total_time": result['total_time'],
        "success": result['success'],
        "ai_score": ai_result['score'],
        "ai_feedback": ai_result['feedback'],
        "assertions": assertions,
        "record_id": test_record.id,
        "final_image": result.get('final_image'),
        "execution_log": result.get('execution_log', []),
        "step_count": result.get('step_count', len(step_list)),
        "completed_count": result.get('completed_count', 0)
    }


@app.post("/api/pipeline/save")
async def save_pipeline(
    request: Request,
    db: Session = Depends(get_db)
):
    data = await request.json()
    name = data.get('name')
    steps_str = data.get('steps')
    
    try:
        steps = json.loads(steps_str)
    except:
        steps = steps_str.split(',')
    
    result = pipeline_engine.save_pipeline_config(db, name, steps)
    return {"id": result.id, "name": result.name, "steps": steps}


@app.get("/api/pipeline/list")
async def list_pipelines(db: Session = Depends(get_db)):
    return pipeline_engine.list_pipelines(db)


@app.get("/api/pipeline/{pipeline_id}")
async def get_pipeline(pipeline_id: int, db: Session = Depends(get_db)):
    pipeline = pipeline_engine.load_pipeline_config(db, pipeline_id)
    if not pipeline:
        raise HTTPException(status_code=404, detail="流水线配置不存在")
    return pipeline


@app.delete("/api/pipeline/{pipeline_id}")
async def delete_pipeline(pipeline_id: int, db: Session = Depends(get_db)):
    from db import delete_pipeline
    success = delete_pipeline(db, pipeline_id)
    if not success:
        raise HTTPException(status_code=404, detail="流水线配置不存在")
    return {"message": "删除成功"}


@app.get("/api/history")
async def get_history(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    skip = (page - 1) * page_size
    records = get_all_test_records(db, skip=skip, limit=page_size)
    total = count_test_records(db)
    
    return {
        "records": [{
            "id": r.id,
            "task_name": r.task_name,
            "original_image": r.original_image,
            "result_image": r.result_image,
            "status_code": r.status_code,
            "response_time": r.response_time,
            "is_png": r.is_png,
            "success_rate": r.success_rate,
            "ai_score": r.ai_score,
            "ai_feedback": r.ai_feedback,
            "assert_result": json.loads(r.assert_result) if r.assert_result else None,
            "pipeline_name": r.pipeline_name,
            "created_at": r.created_at.isoformat()
        } for r in records],
        "total": total,
        "page": page,
        "page_size": page_size
    }


@app.delete("/api/history/{record_id}")
async def delete_history(record_id: int, db: Session = Depends(get_db)):
    success = delete_test_record(db, record_id)
    if not success:
        raise HTTPException(status_code=404, detail="记录不存在")
    return {"message": "删除成功"}


@app.get("/api/ai-score")
async def get_ai_score(image_base64: str = Query(...)):
    result = ai_score_engine.score_image(image_base64)
    return result


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)