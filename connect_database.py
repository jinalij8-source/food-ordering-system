import mysql.connector
# For create connection with database
def connect_db():
    try:
        conn=mysql.connector.connect(
            host="localhost",
            user="root",
            password="@Parijain100",
            database="FOOD_DB"
        )
    except mysql.connector.DatabaseError as e:
        print(e)
    except:
        print("Error into connection database functions!")
    finally:
        if conn.is_connected():
            print("Connected")
        else:
            print("Not Connected")
    return conn

connect_db()