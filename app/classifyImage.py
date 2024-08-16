import torch
import requests
from PIL import Image
from transformers import CLIPProcessor, CLIPModel
#from data import categories
from .data import magentoFunctions as mfunctions

#categories = categories.categories;

device_map = "cuda" if torch.cuda.is_available() else "cpu";

torch.set_default_tensor_type(torch.cuda.FloatTensor);
#device = torch.device(device_map)
#def load_model():
model = CLIPModel.from_pretrained("openai/clip-vit-base-patch16", device_map=device_map)
processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch16")

#model.to(device)
#input_tensor = input_tensor.to(device)
#    return model, processor

def prepare_category_descriptions(categories):
    flat_categories = []
    for main_category, subcategories in categories.items():
    #    for subcategory in subcategories:
    #        category_descriptions.append(f"{subcategory} in {main_category}")
        if subcategories:
            flat_categories.extend(subcategories)
        else:
            flat_categories.append(main_category)
    
    return flat_categories

def flat_categories():
    flattened_categories = []
    for id, name in mfunctions.fetchCategores():
        if (name is not None and name not in flattened_categories):

            flattened_categories.append( name )

    return flattened_categories

def load_and_preprocess_image(image_url, processor, category_descriptions):
    image = Image.open( requests.get(image_url, stream=True, verify=True).raw).convert("RGB")
    inputs = processor(text=category_descriptions, images=image, return_tensors="pt", padding=True)
    return inputs

def get_prediction(model, inputs, category_descriptions):
    with torch.no_grad():
        outputs = model(**inputs)
        logits_per_image = outputs.logits_per_image
        probs = logits_per_image.softmax(dim=1)
    predicted_category = category_descriptions[probs.argmax()]
    return predicted_category

def classify_image(image_path, categories):
    #model, processor = load_model()
    #category_descriptions = prepare_category_descriptions(categories)
    category_descriptions = categories
    inputs = load_and_preprocess_image(image_path, processor, category_descriptions)
    predicted_category = get_prediction(model, inputs, category_descriptions)
    return predicted_category

def get_prediction_with_confidence(model, inputs, category_descriptions):
    with torch.no_grad():
        outputs = model(**inputs)
        logits_per_image = outputs.logits_per_image
        probs = logits_per_image.softmax(dim=1).cpu().numpy()[0]
    
    # Create a dictionary of categories and their confidence scores
    confidence_scores = {category: prob for category, prob in zip(category_descriptions, probs)}
    
    # Get the category with the highest confidence score
    predicted_category = max(confidence_scores, key=confidence_scores.get)
    predicted_confidence = confidence_scores[predicted_category]
    
    return predicted_category, predicted_confidence

def classify_image_with_confidence(image_path, categories):
    #model, processor = load_model()
    #category_descriptions = prepare_flat_category_descriptions(categories)
    category_descriptions = categories
    inputs = load_and_preprocess_image(image_path, processor, category_descriptions)
    predicted_category, confidence_scores = get_prediction_with_confidence(model, inputs, category_descriptions)
    return predicted_category, confidence_scores


if (__name__ == "__main__"):
    #For test only
    image_path = "https://beta.waterbottles.com/media/catalog/product/c/b/cb1f909ddf7fd3e174f191cfdb4e9d8ddffd3179fe7c5f7d48443e6162309f0c_1.jpeg"
    predicted_category = classify_image(image_path, flat_categories())
    print(f'Predicted category: {predicted_category}')
    print(flat_categories())