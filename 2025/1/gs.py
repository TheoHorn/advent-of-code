

def solve(values):
    current_point = 50
    zeroes = 0
    for v in values:
        decal = abs(v)
        for i in range(0,decal):
            if v < 0:
                current_point -= 1
            else:
                current_point += 1

            current_point = current_point % 100

            if current_point == 0:
                zeroes +=1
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