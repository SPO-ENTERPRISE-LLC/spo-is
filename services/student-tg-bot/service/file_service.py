from pathlib import Path


async def document_to_binary(file_path: Path) -> bytes:
    """
    Load a file into a memory as bytes.

    :param file_path: path to file
    :return: bytes of binary data
    """
    with open(file_path, "rb") as file:
        binary_data = file.read()

    return binary_data
