"""PaddleOCR HTTP 服务——接收图片返回识别文字。独立部署，通过 HTTP 调用。"""
from io import BytesIO
from fastapi import FastAPI, File, UploadFile
from paddleocr import PaddleOCR

app = FastAPI(title="OCR Service", version="1.0.0")

# 初始化 PaddleOCR（首次加载模型需要几秒）
# use_angle_cls=True 启用文字方向检测
ocr = PaddleOCR(use_angle_cls=True, lang="ch", use_gpu=False)


@app.post("/ocr")
async def recognize_text(file: UploadFile = File(...)):
    """对上传的图片进行 OCR 文字识别。

    Returns:
        {
            "text": "识别出的完整文本",
            "lines": [{"text": "行文本", "confidence": 0.98, "box": [[x1,y1],...]}]
        }
    """
    content = await file.read()
    # PaddleOCR 接受文件路径或 numpy 数组，此处用字节流传入
    image_bytes = BytesIO(content)
    result = ocr.ocr(image_bytes, cls=True)

    if not result or not result[0]:
        return {"text": "", "lines": []}

    lines = []
    full_text_parts = []
    for line_info in result[0]:
        box = line_info[0]  # 四点坐标
        text = line_info[1][0]  # 识别文字
        confidence = float(line_info[1][1])  # 置信度

        lines.append({
            "text": text,
            "confidence": round(confidence, 4),
            "box": box,
        })
        full_text_parts.append(text)

    full_text = "\n".join(full_text_parts)
    return {"text": full_text, "lines": lines}


@app.get("/health")
async def health():
    return {"status": "ok", "engine": "paddleocr"}
