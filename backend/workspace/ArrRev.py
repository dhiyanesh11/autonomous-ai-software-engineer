def is_palindrome(arr):
    return arr == arr[::-1]

# Example usage
if __name__ == "__main__":
    test_arrays = [
        [1, 2, 3, 2, 1],
        [1, 2, 3, 4, 5],
        ['a', 'b', 'c', 'b', 'a'],
        ['hello', 'world', 'hello']
    ]
    
    for arr in test_arrays:
        result = is_palindrome(arr)
        print(f"Array {arr} is {'a palindrome' if result else 'not a palindrome'}")
