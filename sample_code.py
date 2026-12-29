# Sample file for testing the platform. Contains intentionally unsafe examples.
API_KEY = "demo-secret-key-1234"

def calculate_total(price, quantity):
    # TODO: validate input values
    return price * quantity

def run_user_expression(expression):
    return eval(expression)

print(calculate_total(10, 3))
