# ============================================= Sem Refatoração =====================================================
# Uma loja utiliza um sistema para controlar seu estoque. Os produtos são cadastrados, têm suas quantidades atualizadas conforme as vendas e reposições 
# e podem ser consultados para verificar sua disponibilidade.
# O sistema também permite gerar informações sobre os produtos para exibição no catálogo.
def register_product(products, product_id, name, price, quantity):
    products[product_id] = {
        "id": product_id,
        "name": name,
        "price": price,
        "quantity": quantity,
        "active": True
    }


def sell_product(products, product_id, quantity_sold):
    product = products.get(product_id)

    if product is None:
        raise ValueError("Product not found")

    if not product["active"]:
        raise ValueError("Product is inactive")

    if product["quantity"] < quantity_sold:
        raise ValueError("Insufficient stock")

    product["quantity"] -= quantity_sold

    return product["quantity"]


def restock_product(products, product_id, quantity_added):
    product = products.get(product_id)

    if product is None:
        raise ValueError("Product not found")

    product["quantity"] += quantity_added

    return product["quantity"]


def update_product_price(products, product_id, new_price):
    product = products.get(product_id)

    if product is None:
        raise ValueError("Product not found")

    if new_price <= 0:
        raise ValueError("Invalid price")

    product["price"] = new_price


def get_product_information(products, product_id):
    product = products.get(product_id)

    if product is None:
        return None

    return {
        "name": product["name"],
        "price": product["price"],
        "available": product["quantity"] > 0,
        "quantity": product["quantity"]
    }


def deactivate_product(products, product_id):
    product = products.get(product_id)

    if product is None:
        raise ValueError("Product not found")

    product["active"] = False


def generate_inventory_report(products):
    report = []

    for product in products.values():
        report.append({
            "id": product["id"],
            "name": product["name"],
            "quantity": product["quantity"],
            "total_value": product["price"] * product["quantity"],
            "active": product["active"]
        })

    return report
# ============================================= Com Refatoração =====================================================
# Explicação = Aplicaria a estratégia de Combinar Função em classse. temos varias funções relacionadas a obter de uma  lista de produtos alguma determinar informação ou alterar o valor dela, nesse sentido utilizar essa estratégia transformando em uma classe e armazenando uma variável de uma lista de produtos como atributo para ser acessada quando necessário pelas funções. Também utilizaria a estratégia de Encapsular registro, transformando um registro em uma classe

# Encapsulate Record
class Product:
    def __init__(self, product_id, name, price, quantity):
        self.product_id = product_id
        self.name = name
        self.price = price
        self.quantity = quantity
        self.active = True


# Combine Functions into Class
class Estoque:
    def __init__(self):
        self.products = {}

    def register_product(self, product_id, name, price, quantity):
        product = Product(product_id, name, price, quantity)
        self.products[product_id] = product

    def sell_product(self, product_id, quantity_sold):
        product = self.products.get(product_id)

        if product is None:
            raise ValueError("Product not found")

        if not product.active:
            raise ValueError("Product is inactive")

        if product.quantity < quantity_sold:
            raise ValueError("Insufficient stock")

        product.quantity -= quantity_sold

        return product.quantity

    def restock_product(self, product_id, quantity_added):
        product = self.products.get(product_id)

        if product is None:
            raise ValueError("Product not found")

        product.quantity += quantity_added

        return product.quantity

    def update_product_price(self, product_id, new_price):
        product = self.products.get(product_id)

        if product is None:
            raise ValueError("Product not found")

        if new_price <= 0:
            raise ValueError("Invalid price")

        product.price = new_price

    def get_product_information(self, product_id):
        product = self.products.get(product_id)

        if product is None:
            return None

        return {
            "name": product.name,
            "price": product.price,
            "available": product.quantity > 0,
            "quantity": product.quantity
        }

    def deactivate_product(self, product_id):
        product = self.products.get(product_id)

        if product is None:
            raise ValueError("Product not found")

        product.active = False

    def generate_inventory_report(self):
        report = []

        for product in self.products.values():
            report.append({
                "id": product.product_id,
                "name": product.name,
                "quantity": product.quantity,
                "total_value": product.price * product.quantity,
                "active": product.active
            })

        return report