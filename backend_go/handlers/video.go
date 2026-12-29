package handlers

import (
	"fmt"
	"io"
	"net/http"

	"github.com/go-chi/chi/v5"

	yolo_ocr_v1 "api.com/proto/yolo_ocr/v1"
)

// RegisterVideoHandler registers the raw video stream proxy route on Chi
func RegisterVideoHandler(r chi.Router, yoloClient yolo_ocr_v1.YOLOClient) {
	r.Get("/api/video", func(w http.ResponseWriter, req *http.Request) {
		stream, err := yoloClient.VideoFrame(req.Context(), &yolo_ocr_v1.VideoFrameRequest{})
		if err != nil {
			http.Error(w, "Failed to connect to video stream", http.StatusBadGateway)
			return
		}

		boundary := "frame"
		w.Header().Set("Content-Type", "multipart/x-mixed-replace; boundary="+boundary)
		w.Header().Set("Cache-Control", "no-cache")
		w.WriteHeader(http.StatusOK)

		flusher, _ := w.(http.Flusher)

		for {
			chunk, err := stream.Recv()
			if err == io.EOF {
				return
			}
			if err != nil {
				return
			}

			// Write one MJPEG part per frame from the gRPC stream.
			_, _ = fmt.Fprintf(w, "--%s\r\nContent-Type: image/jpeg\r\nContent-Length: %d\r\n\r\n",
				boundary, len(chunk.GetImage()))
			_, _ = w.Write(chunk.GetImage())
			_, _ = w.Write([]byte("\r\n"))

			if flusher != nil {
				flusher.Flush()
			}
		}
	})
}
