import math

def is_valid_duodecimal(num):
    """Check if the number in string format contains '0'."""
    return '0' not in num

def duodecimal_to_decimal(duodecimal):
    """Convert a valid duodecimal number to decimal."""
    digits = '123456789ABC'
    decimal_value = sum((digits.index(char) + 1) * (12 ** power) for power, char in enumerate(reversed(duodecimal)))
    return decimal_value

def decimal_to_duodecimal(decimal):
    """Convert a decimal number to a valid duodecimal number."""
    if decimal <= 0:
        return None  # Not valid in this context, but for completeness.

    digits = '123456789ABC'
    duodecimal_value = []

    while decimal > 0:
        remainder = (decimal - 1) % 12
        duodecimal_value.append(digits[remainder])
        decimal = (decimal - 1) // 12

    return ''.join(reversed(duodecimal_value))

def operate(duo1, duo2, operation):
    """Perform an operation on two duodecimal numbers."""
    decimal1 = duodecimal_to_decimal(duo1)
    decimal2 = duodecimal_to_decimal(duo2)
    
    if operation == 'add':
        return decimal_to_duodecimal(decimal1 + decimal2)
    elif operation == 'subtract':
        return decimal_to_duodecimal(decimal1 - decimal2) if decimal1 > decimal2 else None
    elif operation == 'multiply':
        return decimal_to_duodecimal(decimal1 * decimal2)
    elif operation == 'divide':
        return decimal_to_duodecimal(decimal1 // decimal2) if decimal2 != 0 else None

def power(duo, exponent):
    """Raise a duodecimal number to an integer power."""
    return decimal_to_duodecimal(duodecimal_to_decimal(duo) ** exponent)

def radical(duo):
    """Calculate the square root of a duodecimal number."""
    decimal_value = duodecimal_to_decimal(duo)
    return decimal_to_duodecimal(int(decimal_value ** 0.5)) if decimal_value >= 0 else None

def factorial(duo):
    """Calculate the factorial of a duodecimal number."""
    decimal_value = duodecimal_to_decimal(duo)
    return decimal_to_duodecimal(math.factorial(decimal_value)) if decimal_value >= 0 else None

def calculator():
    print("CAT")
    while True:
        print("\nOptions:")
        print("+")
        print("-")
        print("*")
        print("/")
        print("^")
        print("R")
        print("!")
        print("Exit")

        choice = input("Select an option : ")

        if choice == 'Exit':
            break

        num1 = input("Enter a duodecimal number: ").upper()
        if not is_valid_duodecimal(num1):
            print("Invalid input! Please try again.")
            continue

        if choice in ['+', '-', '*', '/']:
            num2 = input("Enter second duodecimal number: ").upper()
            if not is_valid_duodecimal(num2):
                print("Invalid input! Please try again.")
                continue

        if choice == '+':
            result = operate(num1, num2, 'add')
        elif choice == '-':
            result = operate(num1, num2, 'subtract')
        elif choice == '*':
            result = operate(num1, num2, 'multiply')
        elif choice == '/':
            result = operate(num1, num2, 'divide')
        elif choice == '^':
            exponent = int(input("Enter the exponent (integer): "))
            result = power(num1, exponent)
        elif choice == 'R':
            result = radical(num1)
        elif choice == '!':
            result = factorial(num1)
        else:
            print("Invalid choice! Please try again.")
            continue

        if result is None:
            print("Operation resulted in an invalid value.")
        else:
            print(f"Result: {result}")

# Run the calculator
calculator()
