import os
import base64
import asyncio
import aiohttp
import ssl
import certifi
from dotenv import load_dotenv
from PIL import Image
from io import BytesIO

# Load API Key from .env
load_dotenv()
STABILITY_API_KEY = os.getenv("STABILITY_API_KEY")

# Create output folder
os.makedirs("Data", exist_ok=True)

# API Endpoint
API_URL = "https://api.stability.ai/v1/generation/stable-diffusion-v1-6/text-to-image"

# SSL context fix for certificate errors
ssl_context = ssl.create_default_context(cafile=certifi.where())

# Generate one image asynchronously
async def generate_single_image(prompt, index, session):
    print(f"🎨 Generating image {index + 1} for: {prompt}")
    try:
        async with session.post(
            API_URL,
            headers={
                "Authorization": f"Bearer {STABILITY_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "text_prompts": [{"text": prompt}],
                "cfg_scale": 8,
                "height": 1024,
                "width": 768,
                "samples": 1,
                "steps": 30
            }
        ) as resp:
            resp.raise_for_status()
            data = await resp.json()

            artifact = data.get("artifacts", [{}])[0]
            image_b64 = artifact.get("base64")

            if not image_b64:
                print(f"❌ Image {index + 1} data missing.")
                return

            image_data = base64.b64decode(image_b64)
            file_path = f"Data/{prompt.replace(' ', '_')}_{index + 1}.png"

            with open(file_path, "wb") as f:
                f.write(image_data)

            img = Image.open(BytesIO(image_data))
            img.show()
            print(f"✅ Image {index + 1} saved at: {file_path}")

    except Exception as e:
        print(f"❌ Error in image {index + 1}: {e}")

# Run 4 images concurrently
async def generate_images(prompt):
    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=ssl_context)) as session:
        tasks = [generate_single_image(prompt, i, session) for i in range(4)]
        await asyncio.gather(*tasks)

# Read prompt from file and trigger generation
def run_once():
    try:
        filepath = os.path.join("Frontend", "Files", "ImageGeneration.data")
        with open(filepath, "r") as f:
            content = f.read().strip()

        if "," in content:
            prompt, status = content.split(",")
            prompt = prompt.strip()
            status = status.strip().lower()

            if status == "true":
                asyncio.run(generate_images(prompt))

                with open(filepath, "w") as f:
                    f.write("False,False")

    except Exception as e:
        print(f"⚠️ Error reading ImageGeneration.data: {e}")

if __name__ == "__main__":
    run_once()






