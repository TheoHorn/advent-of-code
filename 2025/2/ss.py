def solve(a,b):
    print(a)
    print(b)
    value = 0
    for i in range(int(a),int(b)+1):
        val = str(i)
        if len(val) % 2 == 1: 
            continue

        fhalf = val[0:len(val)//2] 
        shalf = val[len(val)//2:len(val)]

        bool = True
        for j in range(len(fhalf)):
            if fhalf[j] != shalf[j]:
                bool = False
                break
        if bool:
            value += i        

    return value


with open("2025/2/input.txt") as f:
    ranges = []
    line = f.readline()
    data = line.split(",")
    value_sum = 0
    for d in data:
        a,b = d.split("-")
        value_sum += solve(a,b)

    print(f"Result: {value_sum}")

