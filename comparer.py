import os

def compare_files(file1_path, file2_path):
    try:
        with open(file1_path, 'r') as file1, open(file2_path, 'r') as file2:
            return file1.read() == file2.read()
    except FileNotFoundError:
        return False

def main():
    # Read the input folder path
    folder_path = input("Enter the path to the folder: ")

    res = True
    # Iterate through each file in the folder
    for file_name in os.listdir(folder_path):
        if file_name.endswith(".vm"):
            file1_path = os.path.join(folder_path, file_name)
            file2_name = file_name + ".cmp"
            file2_path = os.path.join(folder_path, file2_name)

            # Check if the corresponding .cmp file exists
            if os.path.exists(file2_path):
                # Compare the content of the files
                result = compare_files(file1_path, file2_path)
                res = res and result
                # Print the result for each file pair
                print(f"Comparison result for {file_name} and {file2_name}: {result}")
            else:
                print(f"Warning: {file2_name} not found for {file_name}")

    # Print overall result
    print(f"All file pairs are equal: {res}")

if __name__ == "__main__":
    main()
