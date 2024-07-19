from .. import models 
from ..data import categories as cats

name = "4ocean® Bracelet with Hemp Bag"
description = 'Made Of 95% Post-Consumer Recycled Glass Beads With Silica Added For Strength and Durability. 100% Recycled 4ocean Plastic Cord . 100% Recycled Stainless Steel Charm. Handcrafted By Local Artisans On The Tropical Island Of Bali . Each Bracelet Comes In A 4ocean Hemp Bag. Unisex . Waterproof. Adjustable From 7"-13". Purchasing This Product Removes 5 Pounds Of Trash From The World’s Oceans, Rivers And Coastlines. A Must Have Bracelet For Anyone Who Loves The Ocean! . Imprint Is On Pouch, Bracelet Is Sold As Shown. 4ocean Is B Corp Certified. B Corp Certification Is A Designation That A Business Is Voluntarily Meeting High Standards Of Verified Performance, Accountability, And Transparency On Factors From Employee Benefits To Supply Chain Practices And Input Materials. The Standards Are Developed Independently And Cover A Company’s Impact In Key Areas, Including Governance, Workers, Community, Environment, And Customers.'

text = f"{name}. {description}"

print(models.categorize_product(name, description))