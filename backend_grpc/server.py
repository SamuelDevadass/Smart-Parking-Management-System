from concurrent import futures
import grpc
#from servicers import video, detection

#from concurrent import futures
from pathlib import Path
import signal
import sys
import time
#import grpc

"""PROTO_DIR = Path(__file__).resolve().parent / "proto"
if str(PROTO_DIR) not in sys.path:
    sys.path.insert(0, str(PROTO_DIR))"""

from proto import yolo_ocr_pb2_grpc as pb2_grpc
from servicers.detection import OcrServicer
from servicers.video import VideoServicer


def serve(host: str = "[::]:50051", max_workers: int = 8) -> None:
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=max_workers))
    pb2_grpc.add_OcrServicer_to_server(OcrServicer(), server)
    pb2_grpc.add_YOLOServicer_to_server(VideoServicer(), server)

    server.add_insecure_port(host)
    server.start()
    print(f"gRPC server listening on {host}")

    stop_event = False

    def _handle_stop(signum, frame):
        nonlocal stop_event
        stop_event = True

    signal.signal(signal.SIGINT, _handle_stop)
    signal.signal(signal.SIGTERM, _handle_stop)

    try:
        while not stop_event:
            time.sleep(0.5)
    finally:
        server.stop(grace=5).wait()


if __name__ == "__main__":
    serve()