import json
from collections import defaultdict


class Order:
    """Класс, представляющий заказ интернет-магазина."""

    def __init__(self, order_id, customer_name, status, city, items):
        self.__order_id = order_id  # приватный атрибут согласно примечанию
        self.customer_name = customer_name
        self.status = status
        self.city = city
        self.items = items

    @property
    def order_id(self):
        """Геттер для приватного атрибута order_id."""
        return self.__order_id

    def total_amount(self):
        """Сумма заказа: сумма (количество * цена за единицу) по всем товарам."""
        return sum(item["quantity"] * item["unit_price"] for item in self.items)

    def __str__(self):
        return f"Order({self.__order_id}, {self.customer_name}, {self.status})"

    def __eq__(self, other):
        if not isinstance(other, Order):
            return False
        return self.__order_id == other.__order_id


class DeliveredOrder(Order):
    """Наследник Order для доставленных заказов (демонстрация наследования)."""

    def __init__(self, order_id, customer_name, city, items):
        super().__init__(order_id, customer_name, "Delivered", city, items)

    def __str__(self):
        return f"DeliveredOrder({self.order_id}, {self.customer_name})"


def read_data(file_path):
    """Чтение данных из JSON-файла с обработкой ошибок."""
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        print(f"Ошибка: файл {file_path} не найден.")
        return None
    except json.JSONDecodeError:
        print(f"Ошибка: файл {file_path} содержит некорректный JSON.")
        return None


def write_result(file_path, result):
    """Запись результата в JSON-файл с ensure_ascii=False и indent."""
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(result, file, ensure_ascii=False, indent=4)


def build_orders(raw_data):
    """Преобразование словарей в объекты Order с обработкой KeyError."""
    orders = []
    for item in raw_data:
        try:
            order = Order(
                order_id=item["order_id"],
                customer_name=item["customer_name"],
                status=item["status"],
                city=item["city"],
                items=item.get("items", []),
            )
            orders.append(order)
        except KeyError as error:
            print(f"Ошибка: отсутствует ключ {error} в записи заказа.")
    return orders


def count_statuses(orders):
    """1. Количество заказов по каждому статусу."""
    status_counts = defaultdict(int)
    for order in orders:
        status_counts[order.status] += 1
    return dict(status_counts)


def revenue_by_city(orders):
    """2. Выручка по каждому городу (только статус Delivered)."""
    revenue = defaultdict(float)
    for order in orders:
        if order.status == "Delivered":
            revenue[order.city] += order.total_amount()
    return dict(revenue)


def most_popular_product(orders):
    """3. Самый популярный товар по суммарному quantity среди Delivered."""
    product_info = {}  # название -> [категория, суммарное количество]
    for order in orders:
        if order.status != "Delivered":
            continue
        for item in order.items:
            name = item["product"]
            if name not in product_info:
                product_info[name] = [item["category"], 0]
            product_info[name][1] += item["quantity"]

    if not product_info:
        return None

    best_name = max(product_info, key=lambda name: product_info[name][1])
    category, quantity = product_info[best_name]
    return {"product": best_name, "category": category, "total_quantity": quantity}


def top_customers(orders):
    """4. Топ-3 клиента по сумме доставленных заказов."""
    customer_totals = defaultdict(float)
    customer_cities = {}

    for order in orders:
        if order.status != "Delivered":
            continue
        customer_totals[order.customer_name] += order.total_amount()
        customer_cities[order.customer_name] = order.city

    top = sorted(customer_totals.items(), key=lambda pair: pair[1], reverse=True)[:3]
    return [
        {"customer_name": name, "city": customer_cities[name], "total": total}
        for name, total in top
    ]


def main():
    """Точка входа: чтение, обработка, запись результата."""
    raw_data = read_data("V_10_data.json")
    if raw_data is None:
        return

    orders = build_orders(raw_data)

    result = {
        "status_counts": count_statuses(orders),
        "revenue_by_city": revenue_by_city(orders),
        "most_popular_product": most_popular_product(orders),
        "top_3_customers": top_customers(orders),
    }

    write_result("result.json", result)
    print("Результат записан в result.json")


if __name__ == "__main__":
    main()
