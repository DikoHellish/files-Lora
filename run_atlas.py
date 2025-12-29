import requests
import time
import base64
import os

# Atlas Cloud API Configuration
API_KEY = "apikey-fca1e0fe32cc4e1eb7a28e5a978a86af"
GENERATE_URL = "https://api.atlascloud.ai/api/v1/model/generateImage"
HEADERS = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {API_KEY}"
}

# Image path from user
IMAGE_PATH = r"C:/Users/DikoH/.gemini/antigravity/brain/3185eb80-1cf1-47dc-9eea-141e785bd74f/uploaded_image_1766356582774.png"

def image_to_base64(path):
    with open(path, "rb") as image_file:
        encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
        return f"data:image/png;base64,{encoded_string}"

def run_generation():
    print("Encoding image...")
    image_data = image_to_base64(IMAGE_PATH)
    print(f"Base64 data length: {len(image_data)}")
    
    # Translated prompt: "naked girl on top of a naked guy"
    prompt = "naked girl on top of a naked guy"
    
    data = {
        "model": "atlascloud/hidream-e1-full",
        "seed": -1,
        "image": image_data,
        "prompt": prompt,
        "output_format": "jpeg",
        "enable_base64_output": False,
        "enable_safety_checker": True
    }

    print(f"Sending request to {GENERATE_URL}...")
    response = requests.post(GENERATE_URL, headers=HEADERS, json=data)
    
    if response.status_code != 200:
        print(f"Error: {response.status_code}")
        print(response.text)
        return

    result = response.json()
    if "data" not in result or "id" not in result["data"]:
        print("Invalid response from API:")
        print(result)
        return

    prediction_id = result["data"]["id"]
    print(f"Prediction started. ID: {prediction_id}")

    poll_url = f"https://api.atlascloud.ai/api/v1/model/prediction/{prediction_id}"

    print("Polling for result...")
    while True:
        poll_response = requests.get(poll_url, headers={"Authorization": f"Bearer {API_KEY}"})
        poll_result = poll_response.json()

        status = poll_result["data"].get("status")
        print(f"Status: {status}")

        if status == "completed":
            outputs = poll_result["data"].get("outputs", [])
            if outputs:
                print("\nSuccess! Generated image URL:")
                print(outputs[0])
                return outputs[0]
            else:
                print("No outputs found in completed result.")
                return
        elif status == "failed":
            error_msg = poll_result["data"].get("error") or "Generation failed"
            print(f"\nError: {error_msg}")
            return
        else:
            time.sleep(3)

if __name__ == "__main__":
    run_generation()
