# Adapted from RapidOCRAPI 0.2.0. Added thread limits and per-model overrides.
# -*- encoding: utf-8 -*-
# @Author: SWHL
import base64
import io
import os
from typing import Dict, Optional

import numpy as np
from fastapi import FastAPI, Form, UploadFile
from PIL import Image
from rapidocr import RapidOCR


class OCRAPIUtils:
    def __init__(self) -> None:
        params = {
            "EngineConfig.onnxruntime.intra_op_num_threads": 2,
            "EngineConfig.onnxruntime.inter_op_num_threads": 1,
        }
        for component in ("Det", "Cls", "Rec"):
            path = os.getenv(f"{component.lower()}_model_path")
            if path:
                params[f"{component}.model_path"] = path
        self.ocr = RapidOCR(params=params)

    def __call__(
        self, ori_img: Image.Image, use_det=None, use_cls=None, use_rec=None, **kwargs
    ) -> Dict:
        img = np.array(ori_img)
        ocr_res = self.ocr(
            img, use_det=use_det, use_cls=use_cls, use_rec=use_rec, **kwargs
        )

        if ocr_res.boxes is None or ocr_res.txts is None or ocr_res.scores is None:
            return {}

        out_dict = {}
        for i, (boxes, txt, score) in enumerate(
            zip(ocr_res.boxes, ocr_res.txts, ocr_res.scores)
        ):
            out_dict[i] = {"rec_txt": txt, "dt_boxes": boxes.tolist(), "score": score}
        return out_dict


app = FastAPI()
processor = OCRAPIUtils()


@app.get("/")
def root():
    return {"message": "Welcome to RapidOCR API Server!"}


@app.post("/ocr")
def ocr(
    image_file: Optional[UploadFile] = None,
    image_data: str = Form(None),
    use_det: bool = Form(None),
    use_cls: bool = Form(None),
    use_rec: bool = Form(None),
):
    if image_file:
        img = Image.open(image_file.file)
    elif image_data:
        img_bytes = str.encode(image_data)
        img_b64decode = base64.b64decode(img_bytes)
        img = Image.open(io.BytesIO(img_b64decode))
    else:
        raise ValueError(
            "When sending a post request, data or files must have a value."
        )
    ocr_res = processor(img, use_det=use_det, use_cls=use_cls, use_rec=use_rec)

    return ocr_res
