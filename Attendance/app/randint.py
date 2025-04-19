<<<<<<<< HEAD:Attendance/app/randint.py
import random

def number_code():
    return ''.join(random.choices('0123456789', k=12))

random_number = number_code()
print(random_number)
========
# randint.py
import random

def number_code():
    return ''.join(random.choices('0123456789', k=12))

if __name__ == "__main__":
    print(number_code())
>>>>>>>> eba2700 (Improved Web Design and functionality):PROJECT/randint.py
