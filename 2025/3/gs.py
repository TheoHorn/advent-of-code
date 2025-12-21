with open("2025/3/input.txt") as f:
    data = f.readlines()

total = 0
num_size = 12

for line in data:
    numbers = [int(x) for x in line.strip()]
    n = len(numbers)

    if n <= num_size:
        final = int(''.join(map(str, numbers))) if numbers else 0
        print(f"final: {final}")
        total += final
        continue

    final_digits = []
    start = 0
    for pick in range(num_size):
        remaining = num_size - pick - 1
        max_index = n - remaining - 1
        window = numbers[start:max_index+1]
        best = max(window)
        rel_pos = window.index(best)
        abs_pos = start + rel_pos
        final_digits.append(best)
        start = abs_pos + 1

    final = int(''.join(map(str, final_digits))) if final_digits else 0
    print(f"final: {final}")
    total += final

print(total)