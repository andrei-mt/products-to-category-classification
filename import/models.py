from transformers import pipeline, AutoFeatureExtractor, AutoModelForImageClassification
from PIL import Image
import requests
import torch
torch.cuda.empty_cache()

from .data import config
from .data import categories as cats
from .data import magentoFunctions as mfunctions

# Define categories and sub-categories (same as before)
categories = cats.categories
# Flatten categories for initial classification
#flat_categories = list(categories.keys())

def getImageUrl(url_key):
    return url_key if url_key.startswith('http') else f'{config.image_path}{url_key}'

def flatCategories():
    flattened_categories = []
    for category, subcategories in categories.items():
        flattened_categories.append(category)
        for subcategory in subcategories:
            flattened_categories.append( subcategory)

    for id, name in mfunctions.fetchCategores():
        if (name is not None and name not in flattened_categories):
            flattened_categories.append( name )

    return flattened_categories

flat_categories = flatCategories()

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

def searchCategory(image_category, flat_categories, text_category, text_confidence = 0):
    for category in image_category:
        if category in flat_categories:
            if category == text_category:
                main_category = image_category
                break
            else:
                # If different, choose the one with higher confidence
                main_category = text_category if text_confidence > 0.6 else image_category
        else:
            main_category = text_category
    return main_category        

def categorize_product(name, description, image_url = ""):
    # Combine name and description
    text = f"{name}. {description}"
    
    # Perform text-based classification
    text_result = text_classifier(text, flat_categories)
    text_category = text_result['labels'][0]
    text_confidence = text_result['scores'][0]
    
    # Perform image-based classification
    image_category = classify_image(image_url) if image_url else ''

    image_category = image_category.split(",") if image_category else [None]
    main_category =  searchCategory(image_category, flat_categories, text_category, text_confidence)
    
    return main_category,text_confidence

    # Classify sub-category if applicable
    if categories[main_category]:
        sub_result = text_classifier(text, categories[main_category])
        sub_category = sub_result['labels'][0]
        sub_category = searchCategory(image_category, categories[main_category], sub_category, text_confidence)

        return main_category, sub_category
    else:
        return main_category, None