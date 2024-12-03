import random

def number_code():
    return ''.join(random.choices('0123456789', k=12))

random_number = number_code()
print(random_number)