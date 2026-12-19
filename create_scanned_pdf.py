
from PIL import Image

# Open your existing invoice image
image = Image.open("invoice.png").convert("RGB")

# Create an image-only PDF
image.save(
    "scanned_invoice_test.pdf",
    "PDF",
    resolution=300
)

print("Scanned-style PDF created successfully!")
