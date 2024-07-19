import models;

url = "https://beta.waterbottles.test/media/catalog/product//e/d/ed111ae24efea7ee96c3a74391743f4d32576f558624c295ba040b6b93c8c43c.jpeg"

print(models.classify_image(url).split(','))