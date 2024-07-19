import mysql.connector
from . import config

# Connect to your Magento 2 database
db = mysql.connector.connect(**config.db_options)
cursor = db.cursor()

def getTypeId(typeName = 'catalog_product'):
    cursor.execute('SELECT entity_type_id FROM eav_entity_type WHERE entity_type_code = %s', (typeName, ))
    #cursor.execute('SELECT entity_type_id FROM eav_entity_type WHERE entity_type_code ="catalog_product"')
    return cursor.fetchone()[0]

def getAttributeId(attributeCode, typeId):
    cursor.execute('SELECT attribute_id FROM eav_attribute WHERE attribute_code = %s AND entity_type_id = %s', (attributeCode, typeId))
    return cursor.fetchone()[0]

def fetchCategores():
    name_id = getAttributeId('name', getTypeId('catalog_category'));
    cursor.execute("SELECT e.entity_id as id, name_table.value as name\
               FROM catalog_category_entity as e \
               LEFT JOIN(catalog_category_entity_varchar as name_table) \
                    ON (e.entity_id = name_table.entity_id  AND name_table.store_id  = 0 AND name_table.attribute_id = %s) \
               WHERE entity_id < %s \
               ORDER BY e.entity_id DESC \
               ", (name_id, config.max_category_id))
    return cursor.fetchall()