with open("2025/6/input.txt") as f:
    lines = f.readlines()
    
operators_line = lines[-1].strip()
data_lines = lines[:-1]

operators = operators_line.split(" ")
cope = []
for x in operators:
    if x != "":
        cope.append(x)

cdata = []
for line in data_lines:
    cline = []
    for value in line:
        if value == "\n":
            continue
        cline.append(value.strip())
    cdata.append(cline)
print(cdata)
minx = 0
miny = 0
maxx = len(cdata[0])
maxy = len(cdata)

total = 0
index_op = len(cope)-1 
numbers = []
for i in range(maxx-1,-1,-1):
    op = cope[index_op]
    value = ""

    for j in range(maxy):
        value += cdata[j][i]
    if value == "":
        if op == "+":
            total += sum(numbers)
        else:
            x = 1
            for n in numbers:
                x *= n
            total += x
        print(total)
        numbers.clear()
        index_op -= 1
    else:  
        numbers.append(int(value))

if op == "+":
    total += sum(numbers)
else:
    x = 1
    for n in numbers:
        x *= n
    total += x
print(total)
