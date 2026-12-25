def find_duplicates(numbers):
    result = []
    for i in range(len(numbers)):
        for j in range(i+1,len(numbers)):
            if numbers[i] ==numbers[j]:
                if numbers[i] not in result:
                    result.append(numbers[i])
    return result
numbers = list(map(int,input("Enter Numbers : ").split()))
result = find_duplicates(numbers)
print(result)
