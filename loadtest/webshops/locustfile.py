import random
from locust import HttpUser, task, between

class QuickstartUser(HttpUser):
    wait_time = between(5, 9)

    @task
    def api_test(self):
        self.client.get(f"/api/v1/stores/bg_bg/cms-blocks/order_delay_block?bla={random.randint(1,100000)}")

    # @task
    # def index_page(self):
    #     self.client.get("/hello")
    #     self.client.get("/world")

    # @task(3)
    # def view_item(self):
    #     item_id = random.randint(1, 10000)
    #     self.client.get(f"/item?id={item_id}", name="/item")

    # def on_start(self):
    #     self.client.post("/login", {"username":"foo", "password":"bar"})
