# The two puzzles of the page; change a row, or write a puzzle of your own, and press Run
for words in (PART_A, PART_B):
    for digits in solve(words):
        print(digits)

a, b = solve(PART_A), solve(PART_B)
print("part a, solutions:", len(a))  # 1
print("part a, missing:  ", set(range(10)) - set(a[0].values()))  # {9}
print("part b, solutions:", len(b))  # 1
print("part b, missing:  ", set(range(10)) - set(b[0].values()))  # {4}

no_row = PART_A[:5] + ["צקתג"] + PART_A[6:]
print("a changed letter: ", len(solve(no_row)))  # 0
