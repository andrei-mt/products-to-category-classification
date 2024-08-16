from transformers import pipeline, AutoFeatureExtractor, AutoModelForImageClassification, CLIPProcessor, CLIPModel
from PIL import Image
import requests
import torch

from . import classifyImage
torch.cuda.empty_cache()


from .data import config
#from .data import categories as cats
from .data import magentoFunctions as mfunctions


# Define categories and sub-categories (same as before)
#categories = cats.categories
# Flatten categories for initial classification
#flat_categories = list(categories.keys())

def getImageUrl(url_key):

    if url_key is None:
        return '';

    return url_key if url_key and url_key.startswith('http') else f'{config.image_path}{url_key}'

def flatCategories():
    flattened_categories = []
    for id, name in mfunctions.fetchCategores():
        if (name is not None and name not in flattened_categories):

            flattened_categories.append( name )

    return flattened_categories

def reverse_tuples(original_list):
    return [(string, integer) for integer, string in original_list]

flat_categories = flatCategories()
categories = dict(reverse_tuples(mfunctions.fetchCategores()))

# Initialize the zero-shot classification pipeline for text
text_classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli", device="cuda")

def getMainCategory(text_category, text_confidence, image_category, image_confidence):
    if not image_category:
        return text_category

    if not text_category:
        return image_category

    return text_category if text_confidence > image_confidence else image_category;

def categorize_product(name, description, image_url = ""):
    # Combine name and description
    text = f"{name}. {description}"
    
    # Perform text-based classification
    text_result = text_classifier(text, flat_categories)
    text_category = text_result['labels'][0]
    text_confidence = text_result['scores'][0]
    
    # Perform image-based classification
    image_category, image_confidence = classifyImage.classify_image_with_confidence(image_url, flat_categories) if image_url else ['', '0'];
    main_category = getMainCategory(text_category, text_confidence, image_category, image_confidence)
    
    return main_category, text_category, text_confidence, image_category, image_confidence