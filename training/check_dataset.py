import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATASET_DIR = os.path.join(
    BASE_DIR,
    "dataset"
)

folders = {
    "Train Closed": os.path.join(
        DATASET_DIR, "train", "close eyes"
    ),

    "Train Open": os.path.join(
        DATASET_DIR, "train", "open eyes"
    ),

    "Test Closed": os.path.join(
        DATASET_DIR, "test", "close eyes"
    ),

    "Test Open": os.path.join(
        DATASET_DIR, "test", "open eyes"
    )
}


print("\n==============================")
print(" SMARTDRIVE DATASET CHECK")
print("==============================\n")


total_images = 0

for name, path in folders.items():

    if not os.path.exists(path):

        print(f"[ERROR] {name}")
        print(f"Folder not found: {path}\n")

        continue

    files = [
        file for file in os.listdir(path)
        if file.lower().endswith(
            (".jpg", ".jpeg", ".png", ".bmp")
        )
    ]

    count = len(files)

    total_images += count

    print(f"{name}: {count} images")


print("\n------------------------------")
print(f"TOTAL IMAGES: {total_images}")
print("------------------------------")