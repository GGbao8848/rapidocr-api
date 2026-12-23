# RapidOCR API

使用 Docker Compose 部署 CPU 版文字识别服务。宿主机需要 Git、Docker Engine 和 Docker Compose v2，无需安装 Python 或配置 GPU。

## 启动

**仅在可信网络部署。** 服务默认监听所有 IPv4 网卡的 18547 端口，无鉴权。只供本机使用时，在启动前设置 `BIND_ADDRESS=127.0.0.1`。

```sh
git clone https://github.com/GGbao8848/rapidocr-api.git
cd rapidocr-api
docker compose up -d --build
```

无需创建 .env。首次构建需要访问 Docker Hub、PyPI 和 ModelScope。构建时会下载三个 ONNX 模型并按 `models/checksums` 校验 SHA-256，之后模型随镜像启动。

```sh
docker compose ps
curl -fsS http://127.0.0.1:18547/
```

状态为 healthy 即可使用。访问 [接口文档](http://127.0.0.1:18547/docs) 上传图片测试。其他电脑调用时将 127.0.0.1 换成部署机的局域网地址。

## 可选配置

要调整资源或端口，首次执行 `cp .env.example .env`，编辑后执行 `docker compose up -d`。每个进程会分别加载模型。内存较小的电脑建议先把 WORKERS 改为 2，再按实际负载调整。

| 变量 | 默认值 | 用途 |
| --- | --- | --- |
| BIND_ADDRESS | 0.0.0.0 | 宿主机监听地址 |
| OCR_PORT | 18547 | 宿主机端口 |
| WORKERS | 16 | Uvicorn 工作进程数 |
| CPU_LIMIT | 16 | CPU 核数上限，填写正整数 |
| MEM_LIMIT | 16g | 容器内存上限 |

ONNX Runtime 每个模型使用 2 个算子内线程和 1 个算子间线程。默认时区为 Asia/Shanghai，容器随 Docker 自动重启，手动停止后保持停止。

默认使用 PP-OCRv6 small 检测和识别模型、移动版方向分类模型。自定义兼容的 ONNX 文件可放在 `models/`，在 .env 中设置对应的 `det_model_path`、`cls_model_path` 或 `rec_model_path`，例如 `rec_model_path=/models/rec.onnx`。该目录只读挂载，未指定的模型继续使用镜像内的默认版本。

## 调用接口

`POST /ocr` 接收表单。传文件用 `image_file`，传纯 Base64 字符串用 `image_data`。可选布尔字段 `use_det`、`use_cls`、`use_rec` 分别控制检测、方向分类和识别。以下示例在 Linux 下运行。

```sh
curl -F image_file=@sample.png http://127.0.0.1:18547/ocr
base64 -w 0 sample.png | curl --data-urlencode image_data@- http://127.0.0.1:18547/ocr
```

结果按行编号，包含文字、四角坐标和置信度。无完整识别结果时返回 `{}`。

```json
{"0":{"rec_txt":"OCR","dt_boxes":[[2,0],[170,0],[169,88],[2,88]],"score":0.99964}}
```

## 维护

查看日志用 `docker compose logs -f ocr`，停止并移除容器用 `docker compose down`。更新版本时执行以下命令。

```sh
git pull --ff-only
docker compose up -d --build
```

接口代码改编自 [RapidOCRAPI](https://github.com/RapidAI/RapidOCRAPI) 0.2.0，保留 [Apache 2.0 许可证](LICENSE)。推理由 [RapidOCR](https://github.com/RapidAI/RapidOCR) 提供。依赖清单使用 headless OpenCV 替代桌面版本，构建时按清单安装并关闭自动依赖解析。
