"""Read a single line of text and print a greeting.

Prompts with ``"Please enter your name: "`` via ``input()``, preserves the
supplied ``name`` string verbatim, and prints ``"Hello"``, ``name``, and
``"and welcome!"`` separated by single spaces with a trailing newline.

Representative example:
    Input: ``Alice`` -> Output: ``Hello Alice and welcome!``
"""

name = input("Please enter your name: ")
print("Hello", name, "and welcome!")
