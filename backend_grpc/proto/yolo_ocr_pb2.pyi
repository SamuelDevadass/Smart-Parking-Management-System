from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Optional as _Optional

DESCRIPTOR: _descriptor.FileDescriptor

class StartDetectionRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class StartDetectionResponse(_message.Message):
    __slots__ = ("ok",)
    OK_FIELD_NUMBER: _ClassVar[int]
    ok: bool
    def __init__(self, ok: _Optional[bool] = ...) -> None: ...

class StopDetectionRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class StopDetectionResponse(_message.Message):
    __slots__ = ("ok",)
    OK_FIELD_NUMBER: _ClassVar[int]
    ok: bool
    def __init__(self, ok: _Optional[bool] = ...) -> None: ...

class DetectionStatusRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class DetectionStatusResponse(_message.Message):
    __slots__ = ("status", "license_plate", "folder_path")
    STATUS_FIELD_NUMBER: _ClassVar[int]
    LICENSE_PLATE_FIELD_NUMBER: _ClassVar[int]
    FOLDER_PATH_FIELD_NUMBER: _ClassVar[int]
    status: str
    license_plate: str
    folder_path: str
    def __init__(self, status: _Optional[str] = ..., license_plate: _Optional[str] = ..., folder_path: _Optional[str] = ...) -> None: ...

class ProcessFrameRequest(_message.Message):
    __slots__ = ("image",)
    IMAGE_FIELD_NUMBER: _ClassVar[int]
    image: bytes
    def __init__(self, image: _Optional[bytes] = ...) -> None: ...

class ProcessFrameResponse(_message.Message):
    __slots__ = ("ok",)
    OK_FIELD_NUMBER: _ClassVar[int]
    ok: bool
    def __init__(self, ok: _Optional[bool] = ...) -> None: ...

class DetectionFolderRequest(_message.Message):
    __slots__ = ("licensePlate", "action_subfolder", "blob_folder")
    LICENSEPLATE_FIELD_NUMBER: _ClassVar[int]
    ACTION_SUBFOLDER_FIELD_NUMBER: _ClassVar[int]
    BLOB_FOLDER_FIELD_NUMBER: _ClassVar[int]
    licensePlate: str
    action_subfolder: str
    blob_folder: str
    def __init__(self, licensePlate: _Optional[str] = ..., action_subfolder: _Optional[str] = ..., blob_folder: _Optional[str] = ...) -> None: ...

class DetectionFolderResponse(_message.Message):
    __slots__ = ("direct_path",)
    DIRECT_PATH_FIELD_NUMBER: _ClassVar[int]
    direct_path: str
    def __init__(self, direct_path: _Optional[str] = ...) -> None: ...

class VideoFrameRequest(_message.Message):
    __slots__ = ("fps",)
    FPS_FIELD_NUMBER: _ClassVar[int]
    fps: float
    def __init__(self, fps: _Optional[float] = ...) -> None: ...

class VideoFrameResponse(_message.Message):
    __slots__ = ("image", "timestamp_ms")
    IMAGE_FIELD_NUMBER: _ClassVar[int]
    TIMESTAMP_MS_FIELD_NUMBER: _ClassVar[int]
    image: bytes
    timestamp_ms: int
    def __init__(self, image: _Optional[bytes] = ..., timestamp_ms: _Optional[int] = ...) -> None: ...
