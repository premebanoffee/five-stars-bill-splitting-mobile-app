import flet as ft
import re
import json
from google import genai
import sys
import subprocess

from config import ITEM_PHOTO, ROOT, getSecret

TITLE = "Price Estimator"

# title logic created using chat GPT

def llmCall(filePath: str) -> str:
    client = genai.Client(api_key=getSecret("GOOGLE_API_KEY"))
    myfile = client.files.upload(file=filePath)
    prompt = (
      "You are an expert appraisal assistant.\n"
      "Examine the image and reply **only** with a valid JSON object "
      "containing exactly these keys:\n\n"
      "{\n"
      '  "description": "<2-4 well-written sentences describing the item in the image>",\n'
      '  "dollarValueUsd": <integer dollar value of the item in the image>,\n'
      '  "reasoning": "<brief explanation (1-2 sentences) of how you derived the value>"\n'
      "}\n\n"
      "Do not wrap the JSON in markdown, code fences, or additional text. "
      "Return nothing except the JSON object."
    )

    response = client.models.generate_content(
        model=getSecret("LLM_MODEL"),
        contents=[myfile, "\n\n", prompt],
    )
    return response.text.strip()

def build_page(page: ft.Page) -> ft.Container:
    page.title            = TITLE
    page.window.width     = 390
    page.window.height    = 844
    page.window.resizable = False
    page.theme_mode       = ft.ThemeMode.DARK
    page.padding          = 0

    imagePath = None

    # UI widgets created using flet and learned on flet website
    imgPreview = ft.Image(width=400, height=250, visible=False)
    descriptionText = ft.Text()
    priceText = ft.Text(weight=ft.FontWeight.BOLD, size=18)

    def onKeyboard(e: ft.KeyboardEvent):
        imgPreview.update()
        showCameraImage()
    
    page.on_keyboard_event = onKeyboard

    loadPhotoBtn = ft.Text("Press 'A' twice to preview image")

    def showCameraImage():
        try:
            imagePath = str(ITEM_PHOTO)
            imgPreview.src = imagePath
            imgPreview.update()
            imgPreview.visible = True
            print("Image loaded successfully")
        except Exception as e:
            print(f"Error loading image: {e}")
    
    def openCamera(e):
        try:
            subprocess.Popen([sys.executable, str(ROOT / "src" / "camera.py"), str(ITEM_PHOTO)])
            print("Camera process started")
        except Exception as ex:
            print(f"Error starting camera subprocess: {ex}")

    def estimateValue(e):
        if imgPreview.src == None:
            descriptionText.value = "Please take a photo first."
            page.update()
            return

        descriptionText.value = "Analyzing..."
        priceText.value = ""
        page.update()
        raw = llmCall(str(imgPreview.src))

        # JSON parse
        try:
            data = json.loads(raw)
            descriptionText.value = data.get("description", "No description")
            priceText.value = f"Estimated price: ${data.get('dollarValueUsd' , '?')}"
            print(priceText)
            print("\n----- GEMINI REASONING -----")
            print(data.get("reasoning", "No reasoning"))
            print("----------------------------\n")
        except json.JSONDecodeError:
            # what to do in case LLM deviates
            descMatch = re.search(r'"?description"?\s*[:\-]\s*["“](.*?)["”]', raw, re.I | re.S)
            priceMatch = re.search(
                r'"?dollarValueUsd"?\s*[:\-]\s*["$ ]?([\d,.]+)',
                raw,
                re.I
            )
            reasonMatch = re.search(r'"?reasoning"?\s*[:\-]\s*["“](.*?)["”]', raw, re.I | re.S)

            descriptionText.value = descMatch.group(1).strip() if descMatch else "Description not found"
            priceText.value = (
                f"Estimated price: ${priceMatch.group(1).strip()}" if priceMatch else "Price not found"
            )
            if priceText.value[-1] == ',':
                priceText.value = priceText.value[:-1]
            if reasonMatch:
                print("\n----- GEMINI REASONING (fallback) -----")
                print(reasonMatch.group(1).strip())
                print("---------------------------------------\n")

        page.update()

    # Buttons in the app learned how to make through flet website
    
    takePhotoBtn = ft.ElevatedButton(
        "Take Photo",
        icon=ft.icons.CAMERA_ALT_ROUNDED,
        on_click=lambda e: openCamera(e),
        tooltip="Open camera to take a photo",
    )
    textDescription = ft.Text(
        "Take or load one photo at a time. Delete the current image to retake/reload.",
        size=14,
        color=ft.colors.WHITE70, 
        text_align=ft.TextAlign.CENTER,
        italic=True,
        width=page.window.width - 60 if page.window.width else 320, 
    )
    estimateValueBtn = ft.ElevatedButton(
        "Estimate Value",
        icon=ft.icons.PRICE_CHECK_ROUNDED,
        on_click=estimateValue,
        width=page.window.width - 40 if page.window.width else 340,
        tooltip="Estimate the value of the item in the photo",
    )
    
    appBar = ft.Container(
        content=ft.Text(
            "Object Value Finder",
            size=30,
            weight=ft.FontWeight.BOLD,
            color=ft.colors.WHITE,
        ),
        alignment=ft.alignment.center,
        padding=ft.padding.symmetric(vertical=10)
    )

    appButtons = ft.Row(
        [
            takePhotoBtn,
            loadPhotoBtn,
        ],
        alignment=ft.MainAxisAlignment.CENTER, 
        spacing=15,
    )
    viewFinal = ft.Column(
        [
            appBar,
            appButtons,
            textDescription,
            imgPreview,
            descriptionText,
            priceText,
            estimateValueBtn,
        ],
        spacing=20, 
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )

    return ft.Container(
        expand=True,
        alignment=ft.alignment.top_center,
        content=viewFinal
    )