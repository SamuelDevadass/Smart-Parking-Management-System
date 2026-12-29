package handlers

import (
	"context"
	"encoding/json"
	"fmt"
	"io"
	"log"
	"net/http"

	"api.com/models"
	yolo_ocr_v1 "api.com/proto/yolo_ocr/v1"
	"api.com/services"
	"github.com/danielgtaylor/huma/v2"
	"github.com/go-chi/chi/v5"
)

// const pythonBaseURL = "http://localhost:8001"
/*func proxyDetectionRequest(
	w http.ResponseWriter,
	req *http.Request,
	targetURL string,
	contentType string,
) {
	defer req.Body.Close()

	upstreamReq, err := http.NewRequestWithContext(
		req.Context(),
		http.MethodPost,
		targetURL,
		req.Body,
	)
	if err != nil {
		http.Error(w, "Failed to create detection request", http.StatusInternalServerError)
		return
	}

	if contentType != "" {
		upstreamReq.Header.Set("Content-Type", contentType)
	}

	upstreamResp, err := http.DefaultClient.Do(upstreamReq)
	if err != nil {
		http.Error(w, "Failed to reach OCR service", http.StatusBadGateway)
		return
	}
	defer upstreamResp.Body.Close()

	if responseType := upstreamResp.Header.Get("Content-Type"); responseType != "" {
		w.Header().Set("Content-Type", responseType)
	}

	w.WriteHeader(upstreamResp.StatusCode)
	_, _ = io.Copy(w, upstreamResp.Body)
}*/
func RegisterDetectionHandler(r chi.Router, api huma.API, ocrClient yolo_ocr_v1.OcrClient, yoloClient yolo_ocr_v1.YOLOClient) {

	//-------------------Start-Detection-----------------------------
	r.Post("/api/detection/start", func(w http.ResponseWriter, req *http.Request) {
		defer req.Body.Close()

		resp, err := ocrClient.StartDetection(req.Context(), &yolo_ocr_v1.StartDetectionRequest{})
		if err != nil {
			log.Println("Failed to start detection...\nError: ", err)
			http.Error(w, "Failed to start detection", http.StatusBadGateway)
			return
		}
		w.Header().Set("Content-Type", "application/json")
		_ = json.NewEncoder(w).Encode(map[string]any{"ok": resp.GetOk()})

	})

	//-------------------Process-Frame-----------------------------
	r.Post("/api/detection/frame", func(w http.ResponseWriter, req *http.Request) {
		defer req.Body.Close()

		frameBytes, err := io.ReadAll(req.Body)
		if err != nil {
			log.Println("Failed to read frame body...\nError: ", err)
			http.Error(w, "Failed to read frame body", http.StatusBadGateway)
			return
		}

		resp, err := ocrClient.ProcessFrame(req.Context(), &yolo_ocr_v1.ProcessFrameRequest{Image: frameBytes})
		if err != nil {
			log.Println("Failed to process frame...\nError: ", err)
			http.Error(w, "Failed to process frame", http.StatusBadGateway)
			return
		}
		w.Header().Set("Content-Type", "application/json")
		_ = json.NewEncoder(w).Encode(map[string]any{"ok": resp.GetOk()})

	})

	//-------------------Detection-Status-----------------------------
	huma.Register(api, huma.Operation{
		OperationID: "detection-status",
		Method:      http.MethodGet,
		Path:        "/api/detection/status",
	}, func(ctx context.Context, input *struct{}) (
		*models.DetectionStatusResponse, error) {
		status, err := services.GetDetectionStatus(ctx, ocrClient)
		if err != nil {
			log.Println("Unable to reach OCR service:", err)
			return nil, huma.Error500InternalServerError(
				fmt.Sprintf("Failed to reach OCR service: %v", err),
			)
		}
		response := &models.DetectionStatusResponse{}
		response.Body.Status = status.Status
		response.Body.LicensePlate = status.LicensePlate
		response.Body.FolderPath = status.FolderPath
		return response, nil
	})

	//-------------------Stop-Detection-----------------------------
	huma.Register(api, huma.Operation{
		OperationID: "stop-detection",
		Method:      http.MethodPost,
		Path:        "/api/detection/stop",
	}, func(ctx context.Context, input *struct{}) (*models.StopDetectionResponse, error) {

		resp, err := ocrClient.StopDetection(ctx, &yolo_ocr_v1.StopDetectionRequest{})
		if err != nil {
			log.Println("Failed to stop detection...\nError: ", err)
			return nil, huma.Error502BadGateway("Failed to stop detection")
		}
		response := &models.StopDetectionResponse{}
		response.Body.Ok = resp.GetOk()
		return response, nil
	})
}

//-------------------Start-Detection-----------------------------

/*huma.Register(api, huma.Operation{
	OperationID: "start-detection",
	Method:      http.MethodPost,
	Path:        "/api/detection/start",
}, func(ctx context.Context, input *struct{}) (*models.StartDetectionResponse, error) {
	// Read the JPEG bytes sent by React.
	body, err := io.ReadAll(ctx.Value(huma.ContextKey).(*http.Request).Body)
	if err != nil {
		return nil, huma.Error400BadRequest("Failed to read image body")
	}

	// Forward the same JPEG bytes to FastAPI.
	req, err := http.NewRequestWithContext(
		ctx,
		http.MethodPost,
		python_url+"/api/detection/start",
		bytes.NewReader(body),
	)
	if err != nil {
		return nil, huma.Error500InternalServerError("Failed to create OCR request")
	}

	req.Header.Set("Content-Type", "image/jpeg")

	resp, err := http.DefaultClient.Do(req)
	if err != nil {
		return nil, huma.Error500InternalServerError(
			fmt.Sprintf("Failed to reach OCR service: %v", err),
		)
	}
	defer resp.Body.Close()

	if resp.StatusCode < 200 || resp.StatusCode >= 300 {
		return nil, huma.Error500InternalServerError(
			fmt.Sprintf("OCR service returned HTTP %d", resp.StatusCode),
		)
	}

	var pyResp struct {
		Ok bool `json:"ok"`
	}
	if err := json.NewDecoder(resp.Body).Decode(&pyResp); err != nil {
		return nil, huma.Error500InternalServerError("Invalid response from OCR service")
	}

	response := &models.StartDetectionResponse{}
	response.Body.Ok = pyResp.Ok
	return response, nil
})*/
