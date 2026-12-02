with open("2026/2/input.txt") as f:
    order = ["r","o","y","g","b","v"]
    lines = f.readlines()
    total = 0
    for line in lines:
        line = line.strip()
        line = list(line)
        current = "r"
        for c in line:
            aim = c
            jump = order.index(aim) - order.index(current)
            if jump <= 0:
                jump += 6

            print(f"current: {current}, aim: {aim}, jump: {jump}")
            total += jump
            current = aim
    print(total)