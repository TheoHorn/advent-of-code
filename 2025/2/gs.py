def solve(a, b):
    total = 0
    for i in range(int(a), int(b) + 1):
        s = str(i)
        n = len(s)

        # Check for a substring size that repeats to form s, with at least 2 repeats.
        is_repeated = False
        for size in range(1, n // 2 + 1):
            if n % size != 0:
                continue
            block = s[:size]
            if block * (n // size) == s and (n // size) > 1:
                is_repeated = True
                break

        if is_repeated:
            total += i

    return total



with open("2025/2/input.txt") as f:
    line = f.readline().strip()
    parts = [p.strip() for p in line.split(",") if p.strip()]
    value_sum = 0
    for d in parts:
        a, b = d.split("-")
        value_sum += solve(a, b)
    print(f"Result: {value_sum}")

