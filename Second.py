def second_largest(numbers):
    max = None
    second = None
    for i in numbers:
        if max is None or i > max:
            second = max
            max = i
        elif i != max and (second is None or i > second):
            second = i
    return second

numbers = list(map(int,input("Numbers : ").split()))
result = second_largest(numbers)
print(result)
