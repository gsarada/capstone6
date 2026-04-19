from bing_create.main import ImageGenerator
import os
from PIL import Image
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage




class ImageAgent:
    def __init__(self):
        self.cookie_u = os.getenv("cookie_u")
        self.cookie_srchhpgusr = os.getenv("cookie_srchhpgusr")

    def create_image(self, prompt, out_dir='generated_images'):
        # Create output directory if it doesn't exist
        if not os.path.exists(out_dir):
            os.makedirs(out_dir)

        # Initialize the BingCreate object
        # This tool uses reverse engineering of the Bing Image Creator API
        try:
            generator = ImageGenerator(auth_cookie_u=self.cookie_u,
                                       auth_cookie_srchhpgusr=self.cookie_srchhpgusr)

            print(f"Generating images for prompt: '{prompt}'...")

            # Generate images (default is 4 images)
            images = generator.generate(prompt=prompt, num_images=1)

            # Save the images to the directory
            generator.save(
                images=images,
                output_dir=out_dir
            )

            print("Image generation and saving complete.")
            msg = {"type": "image_url", "image_url": images[0]}
            return msg

        except Exception as e:
            print(f"An error occurred: {e}")
            return "Unable to create image"

    def print_image(self, image_dir='generated_images'):
        image_files = [f for f in os.listdir(image_dir) if f.endswith(('.jpg', '.jpeg'))]
        image_files.sort()  # Sort to maintain a consistent order

        if not image_files:
            print(f"No images found in {image_dir}")
        else:
            print(f"Displaying images from {image_dir}:")
            for image_file in image_files:
                img_path = os.path.join(image_dir, image_file)
                img = Image.open(img_path)
                img.show()


if __name__ == "__main__":
    load_dotenv()
    prompt = "cute puppy playing with a small girl"
    image_agent = ImageAgent()
    image_agent.create_image(prompt)
    image_agent.print_image()
