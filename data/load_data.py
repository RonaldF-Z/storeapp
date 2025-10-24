import csv
import psycopg2
import datetime
from decouple import config

conn = psycopg2.connect(
    dbname=config('DB_NAME'), 
    user=config('DB_USER'), 
    password=config('DB_PASSWORD'), 
    host=config('DB_HOST')
)
cursor = conn.cursor()

current_time = datetime.datetime.now()
batch_size_product=150000
batch_size_category=270
products_data,categories_data=[],[]

with open('amazon_categories.csv', mode='r', encoding='utf-8') as file:
    reader = csv.DictReader(file)
    for row in reader:
        category_row=(row['id'],row['category_name']) #en tupla
        categories_data.append(category_row)
        print(len(categories_data))
        if len(categories_data)==batch_size_category:
            print('insertando lote category')
            cursor.executemany("INSERT INTO product_category (id,category_name) values (%s,%s)", categories_data)
            categories_data.clear()
    if categories_data:
        cursor.executemany("INSERT INTO product_category (id,category_name) values (%s,%s)", categories_data)

conn.commit()

with open('amazon_products.csv', mode='r', encoding='utf-8') as file:
    reader = csv.DictReader(file)
    i,j=1,1
    for row in reader:
        product_row=(row['asin'],row['title'],row['category_id'],row['price'],row['imgUrl'],current_time,current_time)
        products_data.append(product_row)
        print(j)
        j+=1
        if len(products_data)>=batch_size_product:
            print(f"Insertando lote {i}")
            cursor.executemany(
                "INSERT INTO product_product (p_id, product_name, category_id, price, image_url, created_at, updated_at) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                products_data)
            products_data = []
            i+=1
            j=1

    if products_data:
        print('Insertando ultimo lote')
        cursor.executemany(
            "INSERT INTO product_product (p_id, product_name, category_id, price, image_url, created_at, updated_at) VALUES (%s, %s, %s, %s, %s, %s, %s)",
            products_data)

conn.commit()

cursor.close()
conn.close()

#DATA EXAMPLE
# asin,         title,                                                               imgUrl,														productURL,							 stars,reviews,price,listPrice,category_id,isBestSeller,boughtInLastMonth
# B014TMV5YE,"Sion Softside Expandable Roller Luggage, Black, Checked-Large 29-Inch",https://m.media-amazon.com/images/I/815dLQKYIYL._AC_UL320_.jpg,https://www.amazon.com/dp/B014TMV5YE,4.5,0,139.99,0.0,104,False,2000
