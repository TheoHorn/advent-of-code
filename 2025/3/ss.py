with open("2025/3/input.txt") as f:
    data = f.readlines()

total = 0
for line in data:
    numbers = [int(x) for x in line.strip()]
    print(numbers)
    n = len(numbers)
    sorted = numbers.copy()
    sorted.sort(reverse=True)
    max = sorted[0]
    place = numbers.index(max)
    if place == len(numbers)-1:
        res = sorted[1]*10 + numbers[place]
    else:
        res = max *10
        second_part = numbers[place+1:]
        second_part.sort(reverse=True)
        res += second_part[0]
    total += res

print(total)