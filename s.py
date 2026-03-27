key = input().split()
key = [int(el) for el in key]
key = tuple(key)
ciphertext = input()

plaintext = ''

for i in range(len(ciphertext)):
    print(i)
    if ciphertext[i].upper() in 'ЁЙЦУКЕНГШЩЗХЪФЫВАПРОЛДЖЭЯЧСМИТЬБЮ':
        new_ord = ord(ciphertext[i]) - key[i % len(key)]
        new_chr = chr(new_ord)
        plaintext += new_chr
    else:
        plaintext += ciphertext[i]

print(plaintext)