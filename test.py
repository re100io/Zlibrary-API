from Zlibrary import Zlibrary
import json


# Create Zlibrary object and login
Z = Zlibrary(email="anxinyucomputer@163.com", password="aaaaasssss123")

# Search for books
results = Z.search(message='The Great Gatsby')

print(json.dumps(results))

# Getting image content
imgcontent = Z.getImage(results["books"][0])

# Writting image content to a file
with open("img.jpg", "wb") as imgfile:
    imgfile.write(imgcontent)