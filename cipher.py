class CaesarCipher:
    """
    Core implementation of the Caesar Cipher algorithm.
    Provides methods for encrypting and decrypting text with support for arbitrary integer shifts.
    """

    @staticmethod
    def encrypt(text: str, shift: int) -> str:
        """
        Encrypts the input text using Caesar Cipher with the specified shift.

        - Shift can be any integer (positive, negative, or larger than 26).
        - Uppercase and lowercase letters are shifted while maintaining their case.
        - Numbers, spaces, and special characters remain unchanged.
        """
        # Normalize the shift to be within the range [0, 25]
        normalized_shift = shift % 26

        result = []
        for char in text:
            if char.isupper():
                # Shift within 'A'-'Z' (ASCII 65 to 90)
                shifted_char = chr((ord(char) - 65 + normalized_shift) % 26 + 65)
                result.append(shifted_char)
            elif char.islower():
                # Shift within 'a'-'z' (ASCII 97 to 122)
                shifted_char = chr((ord(char) - 97 + normalized_shift) % 26 + 97)
                result.append(shifted_char)
            else:
                # Non-alphabetic characters remain unchanged
                result.append(char)

        return "".join(result)

    @staticmethod
    def decrypt(text: str, shift: int) -> str:
        """
        Decrypts the input text using Caesar Cipher with the specified shift.

        Decrypting is mathematically equivalent to encrypting with the negative of the shift.
        """
        return CaesarCipher.encrypt(text, -shift)
