from services import detection, folder_path_service
from pathlib import Path
import sys
import grpc

PROTO_DIR = Path(__file__).resolve().parents[1] / "proto"
if str(PROTO_DIR) not in sys.path:
    sys.path.insert(0, str(PROTO_DIR))

import yolo_ocr_pb2 as pb2
import yolo_ocr_pb2_grpc as pb2_grpc
from services import detection, folder_path_service


class OcrServicer(pb2_grpc.OcrServicer):
    def StartDetection(self, request, context):
        try:
            res = detection.start_detection()
            return pb2.StartDetectionResponse(ok=bool(res.get("ok", False)))
        except RuntimeError as exc:
            context.abort(grpc.StatusCode.FAILED_PRECONDITION, str(exc))
        except Exception as exc:
            context.abort(grpc.StatusCode.INTERNAL, str(exc))

    def StopDetection(self, request, context):
        try:
            res = detection.stop_detection()
            return pb2.StopDetectionResponse(ok=bool(res.get("ok", False)))
        except RuntimeError as exc:
            context.abort(grpc.StatusCode.FAILED_PRECONDITION, str(exc))
        except Exception as exc:
            context.abort(grpc.StatusCode.INTERNAL, str(exc))

    def DetectionStatus(self, request, context):
        try:
            status = detection.get_status()
            return pb2.DetectionStatusResponse(
                status=status.get("status", "idle"),
                license_plate=status.get("license_plate", ""),
                folder_path=status.get("folder_path", ""),
            )
        except Exception as exc:
            context.abort(grpc.StatusCode.INTERNAL, str(exc))

    def ProcessFrame(self, request, context):
        try:
            res = detection.process_detection_frame(request.image)
            return pb2.ProcessFrameResponse(ok=bool(res.get("ok", False)))
        except ValueError as exc:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, str(exc))
        except RuntimeError as exc:
            context.abort(grpc.StatusCode.FAILED_PRECONDITION, str(exc))
        except Exception as exc:
            context.abort(grpc.StatusCode.INTERNAL, str(exc))

    def DetectionFolder(self, request, context):
        try:
            direct_path = folder_path_service.create_folder_path(
                request.license_plate,
                request.action_subfolder,
                request.blob_folder,
            )
            return pb2.DetectionFolderResponse(direct_path=direct_path)
        except ValueError as exc:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, str(exc))
        except Exception as exc:
            context.abort(grpc.StatusCode.INTERNAL, str(exc))