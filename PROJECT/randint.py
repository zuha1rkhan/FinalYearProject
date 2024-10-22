import random

def generate_random_12_digit_number():
    return ''.join(random.choices('0123456789', k=12))

random_number = generate_random_12_digit_number()
print(random_number)