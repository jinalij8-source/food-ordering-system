from connect_database import connect_db 
def add_order(customer_name, quantity, food_item):
    # connection of database
    conn= connect_db()

    #create cursor
    cursor= conn.cursor()

    query= """
    INSERT INTO food_order(customer_name,quantity, food_item)
    VALUES(%s,%s,%s)
    """
    values= (customer_name,quantity, food_item)
    cursor.execute(query, values)
    conn.commit()
    print("Order added successfully!!")
    cursor.close()
    conn.close()
