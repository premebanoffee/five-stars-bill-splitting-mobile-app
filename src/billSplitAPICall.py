import requests
from PIL import Image
import os

from config import RECEIPT_COMPRESSED, getSecret
#USED IN BILL SPLIT PAGE: functions that call the API and compress image.

def compressImage(input_path): #Referred to github copilot
    
    outputPath = str(RECEIPT_COMPRESSED)
    os.makedirs(os.path.dirname(outputPath), exist_ok=True)

    img = Image.open(input_path)
    quality = 95
    if img.mode == 'RGBA' or img.mode == 'PNG':
        img = img.convert('RGB')
    img.save(outputPath, "JPEG", optimize=True, quality=quality)
    
    while os.path.getsize(outputPath) > 200*1024 and quality > 10:
        quality -= 5
        img.save(outputPath, "JPEG", optimize=True, quality=quality)
    
    return outputPath

def turnImageToText(inputPath): #Referred to API Ninja documentation
    apiUrl = 'https://api.api-ninjas.com/v1/imagetotext'
    with open(inputPath, 'rb') as image:
        response = requests.post(apiUrl, files={'image': image},
                                 headers={'X-Api-Key': getSecret('API_NINJAS_KEY')}, timeout=30)
    response.raise_for_status()
    return response.json()
