import csv
import mysql.connector
from .data import config
from . import models

# Connect to your Magento 2 database
db = mysql.connector.connect(**config.db_options)
cursor = db.cursor()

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
               WHERE e.entity_id < %s AND type_id = 'configurable' ORDER BY e.entity_id DESC \
               LIMIT 30", (attribute_name_sql, attribute_image_id, attribute_description_id, lastId))
    return cursor.fetchall()

def processProduct_OLD():
    # Update the product category in the database  
    main_category_query = """
    UPDATE catalog_category_product 
    SET category_id = (SELECT entity_id FROM catalog_category_entity WHERE name = %s)
    WHERE product_id = %s
    """
    cursor.execute(main_category_query, (main_category, entity_id))
    
    if sub_category:
        sub_category_query = """
        INSERT INTO catalog_product_category_subcategory (product_id, subcategory_name)
        VALUES (%s, %s)
        ON DUPLICATE KEY UPDATE subcategory_name = %s
        """
        cursor.execute(sub_category_query, (entity_id, sub_category, sub_category))

# Fetch products from the database

products = fetchProduct()

with open('output.csv', mode='w', newline='') as file:
    writer = csv.writer(file)
    header = ["Image URL", "Entity ID", "Main Category", "Sub Category"]
    writer.writerow(header)
        
    # Categorize products and update the database
    for product in products:
        entity_id, name, image_url_key, description = product
        image_url = models.getImageUrl(image_url_key)
        main_category = models.categorize_product(name, description, image_url)
        #print(image_url,entity_id, main_category, sub_category)
        writer.writerow([image_url, entity_id, main_category])


db.commit()
cursor.close()
db.close()