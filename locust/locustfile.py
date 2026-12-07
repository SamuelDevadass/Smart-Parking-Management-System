import os
import random
from locust import HttpUser, LoadTestShape, task, between

class FullLifecycleParkingUser(HttpUser):
    host = "http://127.0.0.1:8000"
    wait_time = between(2, 5)

    def on_start(self):
        self.image_folder = r'C:\Users\Samuel\Downloads\Sample_Images\test'
        self.image_dataset = []
        self.current_index = 0

        if os.path.exists(self.image_folder):
            for filename in sorted(os.listdir(self.image_folder)):
                if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
                    file_path = os.path.join(self.image_folder, filename)
                    with open(file_path, "rb") as f:
                        self.image_dataset.append((filename, f.read()))
        
        print(f"Loaded {len(self.image_dataset)} images for full lifecycle benchmark.")

    @task
    def simulate_complete_parking_session(self):
        if not self.image_dataset:
            return

        fixed_centre = 4
        fixed_wing = "Kumar Pacific Mall Parking Centre Wing 1"
        fixed_spot_id = "KP-01-1"
        fixed_floor = "B1"
        dummy_plate = "MH-12-UY-0916"

        # 1. Start Detection Session
        with self.client.post("/api/detection/start", json={"wing": fixed_wing, "centre": fixed_centre}, name="/api/detection/start", catch_response=True) as res:
            if res.status_code != 200:
                res.failure("Failed at start detection")
                return

        # ------------------------------------------
        # STEP 2: Process Frame (Send raw bytes)
        # ------------------------------------------
        filename, img_bytes = self.image_dataset[self.current_index]
        headers = {"Content-Type": "image/jpeg"}

        with self.client.post("/api/detection/frame", data=img_bytes, headers=headers, name="/api/detection/frame", catch_response=True, timeout=1.0) as res:
            if res.status_code != 200:
                res.failure(f"Failed at process frame: {res.status_code} - {res.text}")
                return

        # 3. Get Detection Status
        self.client.get("/api/detection/status", name="/api/detection/status", timeout=1.0)

        # 4. Stop Detection
        self.client.post("/api/detection/stop", name="/api/detection/stop", timeout=3.0)

        # 5. Fetch Vehicle (Fixed path parameter)
        with self.client.get(f"/api/vehicles/{dummy_plate}", name="/api/vehicles/{id}", catch_response=True, timeout=10.0) as res:
            if res.status_code != 200:
                res.failure("Failed to fetch vehicle")
                return

        # 6. Mark Entry
        self.client.post("/api/entries", json={
            "license_plate": dummy_plate,
            "centre_id": fixed_centre,
            "wing": fixed_wing,
            "floor":fixed_floor,
            "spot_number": fixed_spot_id,
            "folder_path": self.image_folder
        }, name="/api/entries", timeout=3.0)

        # 7. Mark Exit (Fixed json key to 'license_plate')
        self.client.put("/api/exits", json={"license_plate": dummy_plate}, name="/api/exits", timeout=3.0)

        # 8. Get Latest Bill
        self.client.get(f"/api/bills/{dummy_plate}/latest", name="/api/bills/{id}/latest", timeout=1.0)

        # Advance sequence pointer
        self.current_index = (self.current_index + 1) % len(self.image_dataset)

class MallTrafficShape(LoadTestShape):
    """
    Stages:
    1. First 60s: 5 users (Quiet morning)
    2. Next 120s: Ramp up to 30 users (Lunch/Shopping rush)
    3. Final 60s: Drop back to 5 users (Afternoon lull)
    4. After 240s: Stop test automatically
    """
    stages = [
        {"duration": 60, "users": 5, "spawn_rate": 1},
        {"duration": 180, "users": 30, "spawn_rate": 2},
        {"duration": 240, "users": 5, "spawn_rate": 2},
    ]

    def tick(self):
        run_time = self.get_run_time()

        for stage in self.stages:
            if run_time < stage["duration"]:
                return (stage["users"], stage["spawn_rate"])

        return None  # Returning None cleanly stops the entire load test