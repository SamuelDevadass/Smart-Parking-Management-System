import os
import threading
from locust import HttpUser, LoadTestShape, task, between
from locust import events

DETECTION_LOCK = threading.Lock()

@events.test_start.add_listener
def clear_stuck_session(environment, **kw):
    import requests
    try:
        requests.post(FullLifecycleParkingUser.host + "/api/detection/stop", timeout=10)
    except Exception:
        pass

class FullLifecycleParkingUser(HttpUser):
    host = "https://smart-parking-management-system-go-production.up.railway.app"
    wait_time = between(1,3)

    # Class-level variables shared across user threads for thread-safe assignment
    _lock = threading.Lock()
    _user_counter = 0
    
    # 51 unique plates (must match or exceed your peak user count)
    PLATE_POOL = [f"MH-12-AB-{i}" for i in range(1010, 1061)]

    def on_start(self):
        self.image_folder = r'C:\Users\Samuel\Downloads\Sample_Images\test'
        self.image_dataset = []
        self.current_index = 0

        # Assign each spawned user a unique plate using thread-safe modulo
        with FullLifecycleParkingUser._lock:
            assigned_index = FullLifecycleParkingUser._user_counter % len(FullLifecycleParkingUser.PLATE_POOL)
            FullLifecycleParkingUser._user_counter += 1

        # This user keeps this specific plate for their entire lifecycle
        self.dummy_plate = FullLifecycleParkingUser.PLATE_POOL[assigned_index]
        self.spot_id = f"KP-01-{assigned_index + 1}"

        # Load image dataset
        if os.path.exists(self.image_folder):
            for filename in sorted(os.listdir(self.image_folder)):
                if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
                    file_path = os.path.join(self.image_folder, filename)
                    with open(file_path, "rb") as f:
                        self.image_dataset.append((filename, f.read()))
        
        print(f"User started. Assigned persistent plate: {self.dummy_plate}")

    @task
    def simulate_complete_parking_session(self):
        if not self.image_dataset:
            return

        fixed_centre = 4
        fixed_wing = "Kumar Pacific Mall Parking Centre Wing 1"
        fixed_floor = "B1"

        with DETECTION_LOCK:
            try:
                with self.client.post("/api/detection/start", json={"wing": fixed_wing, "centre": fixed_centre},
                                      name="/api/detection/start", catch_response=True) as res:
                    if res.status_code != 200:
                        res.failure("Failed at start detection")
                        return

                filename, img_bytes = self.image_dataset[self.current_index]
                with self.client.post("/api/detection/frame", data=img_bytes,
                                      headers={"Content-Type": "image/jpeg"},
                                      name="/api/detection/frame", catch_response=True, timeout=30.0) as res:
                    if res.status_code != 200:
                        res.failure(f"Failed at process frame: {res.status_code} - {res.text}")
                        return

                self.client.get("/api/detection/status", name="/api/detection/status", timeout=5.0)
            finally:
                self.client.post("/api/detection/stop", name="/api/detection/stop", timeout=10.0)

        # 5. Fetch Vehicle (Using this user's unique plate)
        with self.client.get(f"/api/vehicles/{self.dummy_plate}", name="/api/vehicles/{id}", catch_response=True, timeout=15.0) as res:
            if res.status_code != 200:
                res.failure("Failed to fetch vehicle")
                return

        # 6. Mark Entry
        self.client.post("/api/entries", json={
            "license_plate": self.dummy_plate,
            "centre_id": fixed_centre,
            "wing": fixed_wing,
            "floor": fixed_floor,
            "spot_number": self.spot_id,
            "folder_path": self.image_folder
        }, name="/api/entries", timeout=3.0)

        # 7. Mark Exit
        self.client.put("/api/exits", json={"license_plate": self.dummy_plate}, name="/api/exits", timeout=3.0)

        # 8. Get Latest Bill
        self.client.get(f"/api/bills/{self.dummy_plate}/latest", name="/api/bills/{id}/latest", timeout=1.0)

        # Advance sequence pointer
        self.current_index = (self.current_index + 1) % len(self.image_dataset)

class MallTrafficShape(LoadTestShape):
    stages = [
        {"duration": 50,  "users": 50, "spawn_rate": 1},   # ramp to 50
        {"duration": 290, "users": 50, "spawn_rate": 1},   # hold 50 for 4 min
    ]

    def tick(self):
        run_time = self.get_run_time()
        for stage in self.stages:
            if run_time < stage["duration"]:
                return (stage["users"], stage["spawn_rate"])
        return None