import requests
import time
from datetime import datetime

BASE_URL = "https://jsonplaceholder.typicode.com/posts"

# Utility 
def timestamp():
    return datetime.now().strftime("%H:%M:%S")

#  GET
def get_post(index):
    response = requests.get(f"{BASE_URL}/{index}")
    data = response.json()
    print(f"[{timestamp()}] GET #{index} -> {response.status_code}, title: {data.get('title')}")
    return data

#  POST 
def create_post(index):
    new_post = {
        "title": f"My Post #{index}",
        "body": f"This is sync post #{index}",
        "userId": 1
    }
    response = requests.post(BASE_URL, json=new_post)
    data = response.json()
    print(f"[{timestamp()}] POST #{index} -> {response.status_code}, id: {data.get('id')}")
    return data

#  PUT
def update_post(index):
    updated_post = {
        "id": index,
        "title": f"Updated Post #{index}",
        "body": f"This post #{index} was updated using PUT",
        "userId": 1
    }
    response = requests.put(f"{BASE_URL}/{index}", json=updated_post)
    data = response.json()
    print(f"[{timestamp()}] PUT #{index} -> {response.status_code}")
    return data

# PATCH 
def patch_post(index):
    patch_data = {"title": f"Patched Title #{index}"}
    response = requests.patch(f"{BASE_URL}/{index}", json=patch_data)
    data = response.json()
    print(f"[{timestamp()}] PATCH #{index} -> {response.status_code}")
    return data

#  DELETE 
def delete_post(index):
    response = requests.delete(f"{BASE_URL}/{index}")
    print(f"[{timestamp()}] DELETE #{index} -> {response.status_code}")
    return {"id": index, "status": response.status_code}

# Batch Runner
def run_batch(operation_name, task_func):
    start = time.time()
    results = [task_func(i) for i in range(1, 101)]  # 100 requests sequentially
    end = time.time()
    print(f"\nCompleted 100 SYNC {operation_name} requests in {end - start:.2f} seconds\n")
    return results

# MAIN 
def main():
    print("==== RUNNING SYNCHRONOUS CRUD REQUESTS ====")
    run_batch("GET", get_post)
    run_batch("POST", create_post)
    run_batch("PUT", update_post)
    run_batch("PATCH", patch_post)
    run_batch("DELETE", delete_post)

if __name__ == "__main__":
    main()


