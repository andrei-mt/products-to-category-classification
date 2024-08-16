import csv
import mysql.connector
from .data import config
from . import models
from . import classifyImage

# Connect to your Magento 2 database
db = mysql.connector.connect(**config.db_options)
cursor = db.cursor()
db.autocommit=True

cursor.execute('SELECT entity_type_id FROM eav_entity_type WHERE entity_type_code ="catalog_product"')
entity_type_id = cursor.fetchone()[0]

attribute_sql = 'SELECT attribute_id FROM eav_attribute WHERE attribute_code = %s AND entity_type_id = %s'
cursor.execute(attribute_sql, ("name", entity_type_id))
attribute_name_sql = cursor.fetchone()[0]

cursor.execute(attribute_sql, ("description", entity_type_id))
attribute_description_id = cursor.fetchone()[0]

cursor.execute(attribute_sql, ("image", entity_type_id))
attribute_image_id = cursor.fetchone()[0]

def fetchProduct(lastId = 1000000):
    cursor.execute("SELECT e.entity_id, name_table.value as name, image_table.value as image, text_table.value as decription  \
               FROM catalog_product_entity as e \
               LEFT JOIN(catalog_product_entity_varchar as name_table)  ON (e.entity_id = name_table.entity_id  AND name_table.store_id  = 0 AND name_table.attribute_id = %s) \
               LEFT JOIN(catalog_product_entity_varchar as image_table) ON (e.entity_id = image_table.entity_id AND image_table.store_id = 0 AND image_table.attribute_id = %s) \
               LEFT JOIN(catalog_product_entity_text    as text_table)  ON (e.entity_id = text_table.entity_id  AND text_table.store_id  = 0 AND text_table.attribute_id = %s) \
               LEFT JOIN(catalog_category_product as cat) ON (cat.product_id = e.entity_id) \
               WHERE e.entity_id < %s AND e.entity_id > 32487 AND type_id = 'configurable' AND \
                    cat.category_id NOT IN (%s) \
               GROUP BY e.entity_id \
               ORDER BY e.entity_id DESC \
               LIMIT 1000", (attribute_name_sql, attribute_image_id, attribute_description_id, lastId, ",".join([str(category) for category in models.categories.values()]) ))
    
    return cursor.fetchall()

def addProductToCategory(entity_id, main_category):
    category_id = models.categories[main_category]
    if not category_id:
        print('Category not in the list %s', category_id)
        exit()

    insertQuery = """
    INSERT IGNORE INTO catalog_category_product (category_id, product_id) VALUES (%s, %s) 
    """
    cursor.execute(insertQuery, (category_id, entity_id))
    return cursor.rowcount

def processProduct():
    # Update the product category in the database  
    main_category_query = """
    INSERT INTO catalog_category_product 
    SET category_id = (SELECT entity_id FROM catalog_category_entity WHERE name = %s)
    WHERE product_id = %s
    """
    cursor.execute(main_category_query, (main_category, entity_id))

# Fetch products from the database
products = fetchProduct(config.lastProductId)

def outputToCSV():
    with open('output3.csv', mode='a', newline='') as file:
        writer = csv.writer(file)
        header = ["Image Url", "Entity ID", "Text", "Result Magento Category", "Image Category", "Image Confidence", "Text Category", "Text Confidence"]
        writer.writerow(header)
            
        # Categorize products and update the database
        for product in products:
            entity_id, name, image_url_key, description = product
            image_url = models.getImageUrl(image_url_key)
            #text = f"{name}. {description}"
            main_category, image_category, image_confidence, text_category, text_confidence = models.categorize_product(name, description, image_url)
            category_id = models.categories[main_category] if models.categories[main_category] else 'none'
            added = addProductToCategory(entity_id, main_category)
            print("Add Product " + str(name) + "( " + str(entity_id) + " ) to category " + str(main_category) + "(" + str(category_id) + ") " + str(added))
            

            writer.writerow([image_url, entity_id, name, main_category, image_category, image_confidence, text_category, text_confidence, added])
           
outputToCSV()

db.commit()
cursor.close()
db.close()