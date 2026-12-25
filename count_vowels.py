def count_vowels(text):
    b = "aeiou"
    sum = 0
    for i in text:  
        if i in b:  
            sum+=1   
    return sum   

a = input("Matn Ra Vared Konid : ")
b = count_vowels(a)
print("count : " , b)
