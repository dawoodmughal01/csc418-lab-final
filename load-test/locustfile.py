from locust import HttpUser, task, between
import random

class WebsiteUser(HttpUser):
    wait_time = between(0.2, 1)

    @task(3)
    def open_homepage(self):
        self.client.get("/")

    @task(1)
    def add_task(self):
        self.client.post(
            "/add",
            data={"title": f"Load Test Task {random.randint(1, 100000)}"}
        )
