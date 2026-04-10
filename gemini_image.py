# import requests
# import base64
# import json
#
# API_KEY = "YOUR_API_KEY"
# url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image-preview:generateContent"
#
# headers = {
#     "Content-Type": "application/json",
#     "X-goog-api-key": "AIzaSyBdCRCCfKPlAcfEe0PMsdSNcThOegD26Iw"
# }
#
# data = {
#     "contents": [
#         {
#             "parts": [
#                 {"text": "Generate an image of a futuristic city with flying cars, cyberpunk style."}
#             ]
#         }
#     ]
# }
#
# resp = requests.post(url, headers=headers, json=data)
# result = resp.json()
#
# # 调试：打印原始 JSON
# print(json.dumps(result, indent=2))
#
# # 尝试保存图片
# for candidate in result.get("candidates", []):
#     for part in candidate["content"]["parts"]:
#         if "inline_data" in part:
#             image_data = part["inline_data"]["data"]
#             image_bytes = base64.b64decode(image_data)
#             with open("output.png", "wb") as f:
#                 f.write(image_bytes)
#             print("✅ 图像已保存: output.png")
#         elif "text" in part:
#             print("说明文字:", part["text"])



import requests
import base64

url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image-preview:generateContent"
headers = {
    "Content-Type": "application/json",
    "x-goog-api-key": "AIzaSyBdCRCCfKPlAcfEe0PMsdSNcThOegD26Iw"
}
data = {
    "contents": [
        {
            "parts": [
                {"text": "Generate an image of a nano banana dish in a fancy restaurant, ultra realistic, 4k resolution."}
            ]
        }
    ]
}

resp = requests.post(url, headers=headers, json=data).json()

if "candidates" in resp:
    part = resp["candidates"][0]["content"]["parts"][0]
    if "inline_data" in part:
        img = base64.b64decode(part["inline_data"]["data"])
        with open("output.png", "wb") as f:
            f.write(img)
        print("✅ 已保存 output.png")
    else:
        print("模型输出:", part)
else:
    print("❌ 出错:", resp)
