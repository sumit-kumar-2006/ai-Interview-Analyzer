import os

for root, dirs, files in os.walk('backend'):
    print(root, files)
