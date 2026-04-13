import sqlite3

with sqlite3.connect('hw.db') as conn:
    cursor = conn.cursor()

    cursor.execute(open('2_1.sql').read())
    print("2_1:", len(cursor.fetchall()), "заказов")

    cursor.execute(open('2_2.sql').read())
    print("2_2:", len(cursor.fetchall()), "покупателей без заказов")