
import cv2
import numpy as np

IMAGE_SIZE = (128, 128)

hog = cv2.HOGDescriptor(
    (128, 128),
    (16, 16),
    (8, 8),
    (8, 8),
    9
)


def extract_features(image):

    if image is None or image.size == 0:
        raise ValueError("Invalid image")

    image = cv2.resize(image, IMAGE_SIZE)

    # HOG texture features
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    hog_features = hog.compute(gray).flatten()

    # HSV colour features
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

    h_hist = cv2.calcHist(
        [hsv], [0], None, [32], [0, 180]
    )

    s_hist = cv2.calcHist(
        [hsv], [1], None, [32], [0, 256]
    )

    v_hist = cv2.calcHist(
        [hsv], [2], None, [32], [0, 256]
    )

    h_hist = cv2.normalize(h_hist, None).flatten()
    s_hist = cv2.normalize(s_hist, None).flatten()
    v_hist = cv2.normalize(v_hist, None).flatten()

    # HSV mean and standard deviation
    mean, std = cv2.meanStdDev(hsv)

    colour_features = np.concatenate([
        h_hist,
        s_hist,
        v_hist,
        mean.flatten(),
        std.flatten()
    ])

    # Combine HOG and HSV
    features = np.concatenate([
        hog_features,
        colour_features
    ])

    return features.astype(np.float32)


def extract_from_path(image_path):

    image = cv2.imread(str(image_path))

    return extract_features(image)


def extract_from_bytes(image_bytes):

    image_array = np.frombuffer(
        image_bytes,
        dtype=np.uint8
    )

    image = cv2.imdecode(
        image_array,
        cv2.IMREAD_COLOR
    )

    return extract_features(image)
