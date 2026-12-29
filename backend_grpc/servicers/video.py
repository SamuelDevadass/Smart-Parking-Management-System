from services import detection

from pathlib import Path
import sys
import time
import grpc

"""PROTO_DIR = Path(__file__).resolve().parents[1] / "proto"
if str(PROTO_DIR) not in sys.path:
    sys.path.insert(0, str(PROTO_DIR))"""

from proto import yolo_ocr_pb2 as pb2
from proto import yolo_ocr_pb2_grpc as pb2_grpc
from services import detection


class VideoServicer(pb2_grpc.YOLOServicer):
    def __init__(self, default_interval_s: float = 0.03):
        self.default_interval_s = default_interval_s

    def VideoFrame(self, request, context):
        interval = (1.0 / request.fps) if request.fps > 0 else self.default_interval_s

        while context.is_active():
            frame_bytes = detection.get_live_frame()
            if frame_bytes:
                yield pb2.VideoFrameResponse(
                    image=frame_bytes,
                    timestamp_ms=int(time.time() * 1000),
                )
            time.sleep(interval)