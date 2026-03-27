from functions.get_files_info import get_files_info

test_cases = [
    (".", "current directory"),
    ("pkg", "'pkg' directory"),
    ("/bin", "'/bin' directory"),
    ("../", "'../' directory"),
]

for directory, label in test_cases:
    print(f"Result for {label}:")
    print(get_files_info("calculator", directory))
