from transformers import pipeline, AutoFeatureExtractor, AutoModelForImageClassification
from PIL import Image
import requests
import torch

import data.categories as cats

# Define categories and sub-categories (same as before)
categories = cats.categories
# Flatten categories for initial classification
flat_categories = list(categories.keys())

# Initialize the zero-shot classification pipeline for text
text_classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli", device="cuda")

# Initialize image classification model
image_model_name = "google/vit-base-patch16-224"
feature_extractor = AutoFeatureExtractor.from_pretrained(image_model_name)
image_model = AutoModelForImageClassification.from_pretrained(image_model_name)

def classify_image(image_url):
    try:
        image = Image.open(requests.get(image_url, stream=True, verify=False).raw)
        inputs = feature_extractor(images=image, return_tensors="pt")
        outputs = image_model(**inputs)
        probs = torch.nn.functional.softmax(outputs.logits, dim=-1)
        predicted_class = image_model.config.id2label[probs.argmax().item()]
        return predicted_class
    except Exception as e:
        print(f"Error processing image: {e} {image_url}")
        return None

def categorize_product(name, description, image_url = ""):
    # Combine name and description
    text = f"{name}. {description}"
    
    # Perform text-based classification
    text_result = text_classifier(text, flat_categories)
    text_category = text_result['labels'][0]
    text_confidence = text_result['scores'][0]
    
    # Perform image-based classification
    image_category = classify_image(image_url) if image_url else []

    # Combine text and image classifications
    if image_category in flat_categories:
        if image_category == text_category:
            main_category = image_category
        else:
            # If different, choose the one with higher confidence
            main_category = text_category if text_confidence > 0.6 else image_category
    else:
        main_category = text_category
    
    # Classify sub-category if applicable
    if categories[main_category]:
        sub_result = text_classifier(text, categories[main_category])
        sub_category = sub_result['labels'][0]
        return main_category, sub_category
    else:
        return main_category, None