'''
from diffusers import StableDiffusionPipeline
import torch

# Load Stable Diffusion model from Hugging Face
model_id = "runwayml/stable-diffusion-v1-5"

# Use torch with GPU if available
device = "cuda" if torch.cuda.is_available() else "cpu"

pipe = StableDiffusionPipeline.from_pretrained(model_id, torch_dtype=torch.float16 if device=="cuda" else torch.float32)
pipe = pipe.to(device)

# Prompt for image
prompt = "A futuristic city skyline at sunset, highly detailed, digital art"

# Generate image
image = pipe(prompt).images[0]

# Save image
image.save("generated_image.png")
print("Image saved as generated_image.png")
'''

from diffusers import StableDiffusionPipeline
import torch

model_id = "runwayml/stable-diffusion-v1-5"   # Public model, no access required
device = "cuda" if torch.cuda.is_available() else "cpu"

pipe = StableDiffusionPipeline.from_pretrained(
    model_id,
    torch_dtype=torch.float16 if device == "cuda" else torch.float32
)
pipe = pipe.to(device)

prompt = "Cat playing football on moon."
image = pipe(prompt).images[0]
image.save("mountain.png")
