

def initImageClassifier():
    # Initialize image classification model
    image_model_name = "google/vit-base-patch16-224"
    feature_extractor = AutoFeatureExtractor.from_pretrained(image_model_name)
    image_model = AutoModelForImageClassification.from_pretrained(image_model_name)
    

def classify_image(image_url):
    try:
        image = Image.open(requests.get(image_url, stream=True, verify=True).raw)
        inputs = feature_extractor(images=image, return_tensors="pt")
        outputs = image_model(**inputs)
        probs = torch.nn.functional.softmax(outputs.logits, dim=-1)
        predicted_class = image_model.config.id2label[probs.argmax().item()]
        return predicted_class
    except Exception as e:
        print(f"Error processing image: {e} {image_url}")
        return None