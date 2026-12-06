def merge_sort(a):
    if len(a) < 2:
        return

    middle = len(a) // 2
    left, right = a[:middle], a[middle:]

    merge_sort(left)
    merge_sort(right)

    i = j = 0

    for k in range(len(a)):
        if j == len(right) or (i < len(left) and left[i] <= right[j]):
            a[k] = left[i]
            i += 1
        else:
            a[k] = right[j]
            j += 1