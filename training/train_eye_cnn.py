import os
import tensorflow as tf

from keras import layers, models
from keras.callbacks import EarlyStopping, ReduceLROnPlateau


# =====================================
# CONFIGURATION
# =====================================

BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

TRAIN_DIR = os.path.join(
    BASE_DIR,
    "dataset",
    "train"
)

TEST_DIR = os.path.join(
    BASE_DIR,
    "dataset",
    "test"
)

PROJECT_DIR = os.path.dirname(BASE_DIR)

MODEL_DIR = os.path.join(
    PROJECT_DIR,
    "models"
)

MODEL_PATH = os.path.join(
    MODEL_DIR,
    "eye_state_model.keras"
)


IMG_HEIGHT = 64
IMG_WIDTH = 64

BATCH_SIZE = 32

EPOCHS = 20

VALIDATION_SPLIT = 0.20

SEED = 123


# =====================================
# CHECK PATHS
# =====================================

if not os.path.exists(TRAIN_DIR):

    raise FileNotFoundError(
        f"Training dataset not found: {TRAIN_DIR}"
    )


if not os.path.exists(TEST_DIR):

    raise FileNotFoundError(
        f"Test dataset not found: {TEST_DIR}"
    )


os.makedirs(
    MODEL_DIR,
    exist_ok=True
)


# =====================================
# LOAD TRAINING DATA
# =====================================

print("\n[INFO] Loading training dataset...\n")


train_dataset = (
    tf.keras.utils.image_dataset_from_directory(
        TRAIN_DIR,

        validation_split=VALIDATION_SPLIT,

        subset="training",

        seed=SEED,

        image_size=(
            IMG_HEIGHT,
            IMG_WIDTH
        ),

        batch_size=BATCH_SIZE,

        label_mode="binary"
    )
)


# =====================================
# LOAD VALIDATION DATA
# =====================================

print("\n[INFO] Loading validation dataset...\n")


validation_dataset = (
    tf.keras.utils.image_dataset_from_directory(
        TRAIN_DIR,

        validation_split=VALIDATION_SPLIT,

        subset="validation",

        seed=SEED,

        image_size=(
            IMG_HEIGHT,
            IMG_WIDTH
        ),

        batch_size=BATCH_SIZE,

        label_mode="binary"
    )
)


# =====================================
# LOAD TEST DATA
# =====================================

print("\n[INFO] Loading test dataset...\n")


test_dataset = (
    tf.keras.utils.image_dataset_from_directory(
        TEST_DIR,

        shuffle=False,

        image_size=(
            IMG_HEIGHT,
            IMG_WIDTH
        ),

        batch_size=BATCH_SIZE,

        label_mode="binary"
    )
)


# =====================================
# CLASS NAMES
# =====================================

class_names = train_dataset.class_names

print("\n================================")
print("CLASS NAMES:", class_names)
print("================================\n")


if len(class_names) != 2:

    raise ValueError(
        "Exactly two classes are required."
    )


# =====================================
# OPTIMIZE DATA PIPELINE
# =====================================

AUTOTUNE = tf.data.AUTOTUNE


train_dataset = train_dataset.prefetch(
    buffer_size=AUTOTUNE
)


validation_dataset = (
    validation_dataset.prefetch(
        buffer_size=AUTOTUNE
    )
)


test_dataset = test_dataset.prefetch(
    buffer_size=AUTOTUNE
)


# =====================================
# DATA AUGMENTATION
# =====================================

data_augmentation = tf.keras.Sequential([

    layers.RandomRotation(
        0.05
    ),

    layers.RandomZoom(
        0.10
    ),

    layers.RandomTranslation(
        height_factor=0.05,
        width_factor=0.05
    )

])


# =====================================
# CNN MODEL
# =====================================

model = models.Sequential([

    layers.Input(
        shape=(
            IMG_HEIGHT,
            IMG_WIDTH,
            3
        )
    ),

    data_augmentation,

    layers.Rescaling(
        1.0 / 255
    ),


    # CNN BLOCK 1

    layers.Conv2D(
        32,
        (3, 3),
        activation="relu",
        padding="same"
    ),

    layers.MaxPooling2D(
        (2, 2)
    ),


    # CNN BLOCK 2

    layers.Conv2D(
        64,
        (3, 3),
        activation="relu",
        padding="same"
    ),

    layers.MaxPooling2D(
        (2, 2)
    ),


    # CNN BLOCK 3

    layers.Conv2D(
        128,
        (3, 3),
        activation="relu",
        padding="same"
    ),

    layers.MaxPooling2D(
        (2, 2)
    ),


    # CLASSIFICATION

    layers.Flatten(),

    layers.Dense(
        128,
        activation="relu"
    ),

    layers.Dropout(
        0.5
    ),

    layers.Dense(
        1,
        activation="sigmoid"
    )
])


# =====================================
# COMPILE
# =====================================

model.compile(

    optimizer="adam",

    loss="binary_crossentropy",

    metrics=[
        "accuracy"
    ]
)


print("\n================================")
print("CNN MODEL SUMMARY")
print("================================\n")


model.summary()


# =====================================
# CALLBACKS
# =====================================

early_stopping = EarlyStopping(

    monitor="val_loss",

    patience=4,

    restore_best_weights=True
)


reduce_lr = ReduceLROnPlateau(

    monitor="val_loss",

    factor=0.5,

    patience=2,

    min_lr=0.00001
)


# =====================================
# TRAIN
# =====================================

print("\n================================")
print("CNN TRAINING STARTED")
print("================================\n")


history = model.fit(

    train_dataset,

    validation_data=validation_dataset,

    epochs=EPOCHS,

    callbacks=[
        early_stopping,
        reduce_lr
    ]
)


# =====================================
# TEST MODEL
# =====================================

print("\n================================")
print("FINAL TESTING")
print("================================\n")


test_loss, test_accuracy = model.evaluate(
    test_dataset
)


print(
    f"\nFINAL TEST ACCURACY: "
    f"{test_accuracy * 100:.2f}%"
)


print(
    f"FINAL TEST LOSS: "
    f"{test_loss:.4f}"
)


# =====================================
# SAVE MODEL
# =====================================

model.save(
    MODEL_PATH
)


print("\n================================")

print(
    "MODEL SAVED SUCCESSFULLY"
)

print(
    MODEL_PATH
)

print("================================\n")