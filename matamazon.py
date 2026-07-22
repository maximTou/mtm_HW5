import json
import sys
import argparse


class InvalidIdException(Exception):
    pass


class InvalidPriceException(Exception):
    pass

class Customer:
    def __init__(self, id, name, city, address):
        if type(id) is not int or type(id) is bool or id < 0:
            raise InvalidIdException("Invalid customer ID")
        self.id = id
        self.name = name
        self.city = city
        self.address = address

    def __repr__(self):
        return f"Customer(id={self.id}, name='{self.name}', city='{self.city}', address='{self.address}')"

class Supplier:
    def __init__(self, id, name, city, address):
        if type(id) is not int or type(id) is bool or id < 0:
            raise InvalidIdException("Invalid supplier ID")
        self.id = id
        self.name = name
        self.city = city
        self.address = address

    def __repr__(self):
        return f"Supplier(id={self.id}, name='{self.name}', city='{self.city}', address='{self.address}')"
class Product:
    def __init__(self, id, name, price, supplier_id, quantity):
        if (type(id) is not int or type(id) is bool or id < 0 or
                type(supplier_id) is not int or type(supplier_id) is bool or supplier_id < 0 or
                type(quantity) is not int or type(quantity) is bool or quantity < 0):
            raise InvalidIdException("Invalid ID or Quantity")

        if (type(price) is not int and type(price) is not float) or type(price) is bool or price < 0:
            raise InvalidPriceException("Invalid price")

        self.id = id
        self.name = name
        self.price = float(price)
        self.supplier_id = supplier_id
        self.quantity = quantity

    def __repr__(self):
        return f"Product(id={self.id}, name='{self.name}', price={self.price}, supplier_id={self.supplier_id}, quantity={self.quantity})"

    def __lt__(self, other):
        return self.price < other.price
class Order:
    def __init__(self, id, customer_id, product_id, quantity, total_price):
        if (type(id) is not int or type(id) is bool or id < 0 or
                type(customer_id) is not int or type(customer_id) is bool or customer_id < 0 or
                type(product_id) is not int or type(product_id) is bool or product_id < 0 or
                type(quantity) is not int or type(quantity) is bool or quantity < 0):
            raise InvalidIdException("Invalid ID or Quantity in Order")

        if (type(total_price) is not int and type(total_price) is not float) or type(total_price) is bool or total_price < 0:
            raise InvalidPriceException("Invalid total price in Order")

        self.id = id
        self.customer_id = customer_id
        self.product_id = product_id
        self.quantity = quantity
        self.total_price = float(total_price)

    def __repr__(self):
        return f"Order(id={self.id}, customer_id={self.customer_id}, product_id={self.product_id}, quantity={self.quantity}, total_price={self.total_price})"


class MatamazonSystem:
    """
    Main system class that stores and manages customers, suppliers, products and orders.

    The system must support:
        - Registering customers/suppliers (with unique IDs across both types).
        - Adding/updating products (must validate supplier existence).
        - Placing orders (validate product existence and stock).
        - Removing objects by ID and type (with dependency constraints).
        - Searching products by name/query and optional max price.
        - Exporting system state to a text file (customers/suppliers/products only).
        - Exporting orders to JSON grouped by supplier origin city.

    Notes:
        - The specification does not require specific internal fields. Any data structures are allowed,
          as long as the behaviors match the spec.
        - A parameterless constructor is required.
    """
    #keys are the object's id and the value is the object itself
    customers = {}
    suppliers = {}
    products = {}
    orders = {}
    order_count = 1

    def __init__(self):
        """
        Initialize an empty Matamazon system.

        Requirements:
            - Must be parameterless.
            - Internal collections may be chosen freely (dict/list, etc.).
        """
        customers = {}
        suppliers = {}
        products = {}
        orders = {}
        order_count = 1


    def register_entity(self, entity, is_customer):
        """
        Register a Customer or Supplier in the system.

        Args:
            entity: A Customer or Supplier object.
            is_customer (bool): True if entity is Customer, False if entity is Supplier.

        Raises:
            InvalidIdException:
                - If the entity ID is invalid.
                - If the entity ID already exists in the system (note: IDs must be unique across
                  customers AND suppliers).
        """
        if is_customer:
            if entity.id in self.customers:
                raise InvalidIdException("Customer ID already exists")

            self.customers[entity.id] = entity
        else:
            if entity.id in self.suppliers:
                raise InvalidIdException("Supplier ID already exists")
            self.suppliers[entity.id] = entity

    def add_or_update_product(self, product):
        """
        Add a new product or update an existing product.

        Behavior:
            - If product does not exist in system: add it.
            - If product exists:
                - It must belong to the same supplier as the existing one (same supplier_id),
                  otherwise raise InvalidIdException.
                - Update the stored product's fields according to the new product.

        Args:
            product: A Product object.

        Raises:
            InvalidIdException:
                - If the supplier_id does not exist in the system.
                - If attempting to update a product but supplier_id differs from the existing product.
        """
        if product not in self.products:
            self.products[product.id] = product
        elif product.supplier_id != self.products[product.id].supplier_id:
            raise InvalidIdException("Supplier ID does not match existing product")
        elif product.supplier_id not in self.suppliers.keys():
            raise InvalidIdException("Supplier ID does not exist in the system")
        else:
            self.products[product.id] = product

    def place_order(self, customer_id, product_id, quantity=1):
        """
        Place an order for a product by a customer.

        Args:
            customer_id (int): Customer ID.
            product_id (int): Product ID.
            quantity (int, optional): Quantity to order. Defaults to 1.

        Returns:
            str: Status message according to specification:
                - "The order has been accepted in the system"
                - "The product does not exist in the system"
                - "The quantity requested for this product is greater than the quantity in stock"

        Behavior:
            - If product does not exist: return the relevant message.
            - If quantity requested > stock: return the relevant message.
            - Otherwise:
                - Decrease product stock by quantity.
                - Create a new Order with an auto-incremented system ID (starting at 1).
                - Store the order in the system.
                - Return success message.

        Notes:
            - The specification assumes quantity is an integer.
        """
        if product_id not in self.products.keys():
            return "The product does not exist in the system"
        elif quantity > self.products[product_id].quantity:
            return "The quantity requested is greater than the quantity in stock"
        else:
            self.products[product_id].quantity -= quantity
            price: float = self.products[product_id].price * quantity
            self.orders[self.order_count] = Order(self.order_count, customer_id, product_id, quantity, price)
            self.order_count += 1
            return "The order has been accepted in the system"


    def remove_object(self, _id, class_type):
        """
        Remove an object from the system by ID and type.

        Args:
            _id (int): Object ID to remove.
            class_type (str): One of: "Customer", "Supplier", "Product", "Order"
                              (exact casing/spelling per assignment).

        Returns:
            int | None:
                - If removing an Order: return the ordered quantity of that order (to restore stock).
                - Otherwise: no return value required.

        Raises:
            InvalidIdException:
                - If _id is not a valid non-negative integer.
                - If attempting to remove a Customer/Supplier/Product that still has dependent orders
                  in the system (i.e., orders that were not removed).
                - Additional InvalidIdException conditions as required by specification.
        """
        if _id < 0 or not isinstance(_id, int):
            raise InvalidIdException("Invalid ID")
        if class_type in ["customer", "supplier", "product"]:
            if class_type == "customer" and any(order.customer_id == _id for order in self.orders.values()):
                raise InvalidIdException("Customer still has dependent orders")
            elif class_type == "supplier" and any(order.supplier_id == _id for order in self.orders.values()):
                raise InvalidIdException("Supplier still has dependent orders")
            elif any(order.product_id == _id for order in self.orders.values()):
                raise InvalidIdException("Product still has dependent orders")
        if class_type == "order":
            quant = self.orders[_id].quantity
            self.products[self.orders[_id].product_id].quantity += quant
            del self.orders[_id]
            return
        else:
            del self.products[_id]
            return

    def search_products(self, query, max_price=None):
        """
        Search products by query in the product name, and optionally filter by max_price.

        Args:
            query (str): Product name or part of product name.
            max_price (float, optional): If provided, only return products with price <= max_price.

        Returns:
            list[Product]:
                - Products that match the query and have quantity != 0,
                - Sorted by ascending price.
                - If no matching products exist, return an empty list.
        """
        prod_list: prod_list[Product] = []
        for product in self.products.values():
            if query in product.name and product.quantity != 0:
                if max_price is None or product.price <= max_price:
                    prod_list.append(product)
        return sorted(prod_list, key=lambda x: x.price)

    def export_system_to_file(self, path):
        """
        Export system state (customers, suppliers, products) to a text file.

        Args:
            path (str): Output file path.

        Behavior:
            - Write each object on its own line, using the object's print/str representation.
            - Orders must NOT be included.
            - No constraint on the ordering of objects in the output.

        Raises:
            OSError (or any file-open exception): Must be propagated to the caller.
        """
        with open(path, "w") as f:
            for customer in self.customers.values():
                print(customer, file=f)
            for supplier in self.suppliers.values():
                print(supplier, file=f)
            for product in self.products.values():
                print(product, file=f)

    def export_orders(self, out_file):
        """
        Export orders in JSON format grouped by origin city.

        Args:
            out_file (file-like)

        Behavior (per specification):
            - Produce a JSON object where:
                - Keys: origin city (supplier city) for each order.
                - Values: list of strings representing orders (format as specified in section 4.1.4).
            - Order lists can be in any order.
            - No requirement on key ordering.

        Raises:
            Any exception during writing: Must be propagated to the caller.

        Notes:
            - The order origin city is the supplier city of the ordered product.
        """
        city_dict = {}
        for order in self.orders.values():
            if self.suppliers[self.products[order.product_id].supplier_id].city not in city_dict:
                city_dict[self.suppliers[self.products[order.product_id].supplier_id].city] = [str(order)]
            else:
                city_dict[self.suppliers[self.products[order.product_id].supplier_id].city].append(str(order))
        for city, orders in city_dict.items():
            json_string = json.dumps({city: orders})
            out_file.write(json_string)


def load_system_from_file(path):
    """
    Load a MatamazonSystem from an input file.

    Args:
        path (str): Path to a text file containing customers, suppliers and products.

    Returns:
        MatamazonSystem: Initialized system with the data found in the file.

    Behavior:
        - The file lines contain objects in the format produced by export_system_to_file (section 4.2).
        - Lines may appear in any order (e.g., product lines can appear before supplier lines).
        - Illegal lines may be ignored.
        - If an exception occurs during the creation of any required object due to invalid data,
          the function should stop and propagate the exception (as specified).

    Notes:
        - The assignment hints that eval() may be used.
    """

    system = MatamazonSystem()
    with open(path, 'r') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                obj = eval(line)
            except (SyntaxError, NameError, TypeError):
                continue
            if type(obj) is Customer:
                system.register_entity(obj, True)
            elif type(obj) is Supplier:
                system.register_entity(obj, False)
            elif type(obj) is Product:
                system.add_or_update_product(obj)
    return system


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="MataMazon System")
    parser.add_argument('-l', '--log', type=str)
    parser.add_argument('-o', '--output', type=str)
    parser.add_argument('-s', '--system', type=str)
    parser.add_argument('-os', '--output-system', type=str)
    args, unknown = parser.parse_known_args()
    if not args.log or not args:
        print("Usage: python3 matamazon.py -l < matamazon_log > -s < matamazon_system > -o <output_file> -os <out_matamazon_system>")
        sys.exit(1)
    if unknown:
        print("Usage: python3 matamazon.py -l < matamazon_log > -s < matamazon_system > -o <output_file> -os <out_matamazon_system>")
        sys.exit(1)
    try:
        with open(args.log, 'r') as logs:
            mtm_sys = MatamazonSystem()
            if args.system:
                mtm_sys = load_system_from_file(args.system)
            for line in logs:
                words = line.split()
                words = [word.replace("_", " ") for word in words]
                if words[0] == "register":
                    if words[1] == "customer":
                        mtm_sys.register_entity(Customer(int(words[2]), words[3], words[4], words[5]), True)
                    elif words[1] == "supplier":
                        mtm_sys.register_entity(Supplier(int(words[2]), words[3], words[4], words[5]), False)
                elif words[0] == "add" or words[0] == "update":
                    mtm_sys.add_or_update_product(Product(int(words[1]), words[2], float(words[3]), int(words[4]), int(words[5])))
                elif words[0] == "order":
                    if len(words) < 4:
                        mtm_sys.place_order(int(words[1]), int(words[2]))
                    else:
                        mtm_sys.place_order(int(words[1]), int(words[2]), int(words[3]))
                elif words[0] == "remove":
                    mtm_sys.remove_object(int(words[2]), words[1])
                elif words[0] == "search":
                    if len(words) < 3:
                        mtm_sys.search_products(words[1])
                    else:
                        mtm_sys.search_products(words[1], float(words[2]))

        if args.output_system:
            mtm_sys.export_system_to_file(args.output_system)
        if args.output:
            with open(args.output, 'w') as out_file:
                mtm_sys.export_orders(out_file)
    except Exception as e:
        print(e)
        print("The matamazon script has encountered an error")
        sys.exit(1)