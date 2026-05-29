def greet(name):
    print("Hello, " + name)

def add_numbers(a, b):
    result= a + b
    return result

def factorial(n):
    if n==1:
        return 1
    else:
        return n*factorial(n-1)

def  check_even(number):
 if number%2==0:
  print("Even")
 else:
  print("Odd")

def list_sum(items ):
    total=0
    for i in items:
        total=total+i
    return total
