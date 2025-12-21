

def solve(values):
    current_point = 50
    zeroes = 0
    for v in values:
        new_point = current_point + v
        new_point = new_point % 100
        if new_point == 0:
            zeroes += 1
        current_point = new_point
    return zeroes
         
with open("2025/1/input.txt") as f:
    rotations = [str(line.strip()) for line in f.readlines()]
    values = []
    for r in rotations:
        if r[0] == "L":
            values.append(-int(r[1:]))
        else:
            values.append(int(r[1:]))

    print(solve(values))