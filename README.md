# RapidOCR API

在 CPU 上运行的中文、英文图片文字识别服务。容器自带 Python 环境和默认 ONNX 模型，宿主机只需 Git、Podman 和 Compose 提供程序（如 podman-compose）。

## 启动

```sh
git clone https://github.com/GGbao8848/rapidocr-api.git
cd rapidocr-api
./start.sh
```

启动脚本执行 `podman compose up -d --build`。使用 Docker 时将最后一行换成 `./start.sh docker` 或 `docker compose up -d --build`。首次构建需要访问 Docker Hub、PyPI 和 ModelScope。模型下载后会与 `models/checksums` 中的 SHA-256 比对，正常启动时无需重复下载。

启动后访问 [交互文档](http://127.0.0.1:18547/docs)，或运行以下命令。

```sh
podman compose ps
curl -fsS http://127.0.0.1:18547/
./examples/ocr.sh ./sample.png  # 换成自己的图片路径
```

## 配置

如需修改配置，首次执行 `cp .env.example .env`，编辑后重新运行启动脚本。已有服务占用 18547 时，请先改为其他端口，例如 `OCR_PORT=28547`。示例脚本可通过 `OCR_URL=http://127.0.0.1:28547 ./examples/ocr.sh sample.png` 指定地址。

| 变量 | 默认值 | 用途 |
| --- | --- | --- |
| BIND_ADDRESS | 127.0.0.1 | 仅本机访问。服务无鉴权，需共享时绑定可信内网地址并限制访问来源 |
| OCR_PORT | 18547 | 宿主机端口 |
| WORKERS | 2 | 每个进程单独加载模型，增加进程前请预留内存 |
| CPU_LIMIT | 2 | CPU 核数上限 |
| MEM_LIMIT | 4g | 内存上限 |

ONNX Runtime 每个模型使用 2 个算子内线程和 1 个算子间线程。高并发部署可按机器资源调整，例如 16 个进程、16 核上限、16g 内存上限。实际吞吐和内存占用取决于图片及并发量。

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

```sh
podman compose logs -f ocr
git pull --ff-only
./start.sh
podman compose down
```

以上分别用于查看日志、拉取更新、重新构建启动、停止并移除本项目容器。Docker 用户将 podman 替换为 docker 并使用 `./start.sh docker`。

接口代码改编自 [RapidOCRAPI](https://github.com/RapidAI/RapidOCRAPI) 0.2.0，保留 [Apache 2.0 许可证](LICENSE)。推理由 [RapidOCR](https://github.com/RapidAI/RapidOCR) 提供。依赖清单使用 headless OpenCV 替代桌面版本，构建时按清单安装并关闭自动依赖解析。
